from __future__ import annotations

import json
from pathlib import Path
import sqlite3


def _json_for_html(value: object) -> str:
    return json.dumps(value, ensure_ascii=False).replace("<", "\\u003c")


def write_explorer(
    connection: sqlite3.Connection,
    output_path: Path,
    *,
    taxonomy_version: str,
    include_provisional: bool = False,
) -> int:
    topics = [
        {"id": row[0], "category": row[1], "description": row[2]}
        for row in connection.execute(
            """
        SELECT topic_id, category, description
        FROM taxonomy_topics
        WHERE version = ?
        ORDER BY category, topic_id
        """,
            (taxonomy_version,),
        )
    ]
    observations = connection.execute(
        """
        SELECT o.id, o.evidence_statement_id, o.source_locator, o.sub_area_id, o.stream,
               o.attributed_to, o.subject_model, o.published_at, o.date_quality,
               o.challenge_level, o.mean_challenge_level,
               o.evidence_stage, o.severity, o.prevalence,
               o.mitigation, o.direction, o.summary, o.quote, o.judge_agreement,
               o.needs_audit, o.contested, o.review_status, o.created_at,
               es.review_status,
               a.title, a.canonical_url, a.url,
               (SELECT decision FROM observation_reviews r
                WHERE r.observation_id = o.id ORDER BY r.id DESC LIMIT 1),
               (SELECT reviewer FROM observation_reviews r
                WHERE r.observation_id = o.id ORDER BY r.id DESC LIMIT 1),
               (SELECT summary FROM observation_reviews r
                WHERE r.observation_id = o.id ORDER BY r.id DESC LIMIT 1)
        FROM observations AS o
        JOIN evidence_statements AS es ON es.id = o.evidence_statement_id
        JOIN articles AS a ON a.url = o.article_url
        WHERE o.taxonomy_version = ?
          AND es.is_current = 1 AND a.is_current = 1
          AND es.review_status != 'rejected'
          AND (? = 1 OR es.review_status = 'accepted')
          AND o.source_hash = a.content_hash
        ORDER BY o.published_at, o.id
        """,
        (taxonomy_version, int(include_provisional)),
    ).fetchall()
    data = []
    for row in observations:
        (
            observation_id, evidence_id, source_locator, topic_id, stream, attributed_to,
            subject_model, published_at, date_quality, challenge_level, mean_challenge_level,
            evidence_stage, severity, prevalence, mitigation, direction,
            summary, quote, judge_agreement, needs_audit, contested,
            review_status, created_at, evidence_review_status, title, canonical_url, url,
            review_decision, reviewer, review_summary,
        ) = row
        judges = connection.execute(
            """
            SELECT vendor, provider_model, returned_model, challenge_level, answer_json
            FROM observation_judges
            WHERE observation_id = ?
            ORDER BY id
            """,
            (observation_id,),
        ).fetchall()
        data.append(
            {
                "id": observation_id,
                "evidence_id": evidence_id,
                "source_locator": source_locator,
                "topic_id": topic_id,
                "stream": stream,
                "attributed_to": attributed_to,
                "subject_model": subject_model,
                "published_at": published_at,
                "date_quality": date_quality,
                "challenge_level": challenge_level,
                "mean_challenge_level": mean_challenge_level,
                "evidence_stage": evidence_stage,
                "severity": severity,
                "prevalence": prevalence,
                "mitigation": mitigation,
                "direction": direction,
                "summary": summary,
                "quote": quote,
                "judge_agreement": judge_agreement,
                "needs_audit": bool(needs_audit),
                "contested": bool(contested),
                "review_status": review_status,
                "evidence_review_status": evidence_review_status,
                "created_at": created_at,
                "title": title,
                "source_url": canonical_url or url,
                "human_review": (
                    {
                        "decision": review_decision,
                        "reviewer": reviewer,
                        "summary": review_summary,
                    }
                    if review_decision
                    else None
                ),
                "judges": [
                    {
                        "vendor": judge[0],
                        "provider_model": judge[1],
                        "returned_model": judge[2],
                        "challenge_level": judge[3],
                        "answer": json.loads(judge[4]),
                    }
                    for judge in judges
                ],
            }
        )

    release_markers = [
        {
            "organization": row[0],
            "model_name": row[1],
            "version_label": row[2],
            "release_date": row[3],
            "statement": row[4],
            "source_url": row[5] or row[6],
        }
        for row in connection.execute(
            """
            SELECT mr.organization, mr.model_name, mr.version_label,
                   mr.release_date, es.statement_text, a.canonical_url, a.url
            FROM model_releases AS mr
            JOIN evidence_statements AS es ON es.id = mr.source_statement_id
            JOIN articles AS a ON a.url = es.article_url
            WHERE es.review_status = 'accepted' AND es.is_current = 1
              AND a.is_current = 1 AND es.source_hash = a.content_hash
            ORDER BY mr.release_date, mr.organization, mr.model_name
            """
        )
    ]

    html = r"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>AI Safety Evidence Explorer</title>
<style>
:root { color-scheme: light; font: 16px/1.5 system-ui, sans-serif; color: #17212b; background: #f4f6f8; }
body { max-width: 1160px; margin: 0 auto; padding: 24px; }
h1, h2 { line-height: 1.2; }
.panel { background: white; border: 1px solid #d9e0e6; border-radius: 10px; padding: 18px; margin: 16px 0; }
.controls { display: flex; flex-wrap: wrap; gap: 16px; align-items: center; }
label { font-weight: 650; }
select { font: inherit; padding: 7px 10px; max-width: 100%; }
.legend { display: flex; flex-wrap: wrap; gap: 18px; color: #475569; }
.dot { display: inline-block; width: 11px; height: 11px; border-radius: 50%; margin-right: 5px; }
.frontier { color: #a34025; } .independent { color: #087b74; }
.frontier .dot, circle.frontier { background: #b94b2b; fill: #b94b2b; }
.independent .dot, circle.independent { background: #07877d; fill: #07877d; }
svg { width: 100%; min-height: 260px; overflow: visible; }
.axis { stroke: #cbd5e1; stroke-width: 1; } .axis-label { fill: #475569; font-size: 12px; }
.ledger { display: grid; gap: 10px; }
.item { border-left: 4px solid #94a3b8; padding: 10px 14px; background: #f8fafc; }
.item.frontier { border-color: #b94b2b; } .item.independent { border-color: #07877d; }
.item p { margin: 6px 0; } .meta, .muted { color: #5b6570; font-size: .92rem; }
.badge { display: inline-block; border-radius: 12px; background: #e8edf2; padding: 1px 8px; margin-right: 5px; font-size: .85rem; }
.badge.alert { color: #7a3015; background: #ffeadf; }
.badge.review { color: #155e35; background: #dcfce7; }
a { color: #145a9e; } .empty { color: #5b6570; }
@media (max-width: 640px) { body { padding: 12px; } .panel { padding: 12px; } }
</style>
</head>
<body>
<h1>AI Safety Evidence Explorer</h1>
<p class="muted">Machine-judged evidence observations, separated from urgency assessments. Individual CLs are 0-9; a displayed mean may be fractional and is not consensus. Confidence is uncalibrated and intentionally not reported.</p>
<p id="scope-warning" class="muted">__SCOPE__</p>
<section class="panel controls">
  <label>Topic <select id="topic"></select></label>
  <label>Stream <select id="stream">
    <option value="all">Both streams</option>
    <option value="frontier_claim">Frontier claims</option>
    <option value="independent_observation">Independent observations</option>
  </select></label>
  <label>Through year <input id="year" type="range" min="0" max="0" value="0" disabled></label>
  <span id="year-label" class="muted">All years</span>
  <span id="counts" class="muted"></span>
</section>
<section class="panel">
  <h2>Topic and stream coverage</h2>
  <div id="gaps" class="ledger"></div>
</section>
<section class="panel">
  <h2>Recent score movement</h2>
  <p class="muted">When both judges return a CL, the displayed score and movement use their arithmetic mean. Per-judge answers remain visible; any disagreement or uncertainty still requires audit. Change is descriptive, not a calibrated trend.</p>
  <div id="movers" class="ledger"></div>
</section>
<section class="panel">
  <h2>Challenge level over time</h2>
  <div class="legend">
    <span class="frontier"><i class="dot"></i>Frontier claim</span>
    <span class="independent"><i class="dot"></i>Independent observation</span>
  </div>
  <svg id="chart" viewBox="0 0 900 330" role="img" aria-label="Challenge level trend by evidence stream"></svg>
  <p id="chart-empty" class="empty" hidden>No dated judge scores for this selection. Undated or unscorable records remain in the ledger below.</p>
</section>
<section class="panel">
  <h2>Explicit model-release markers</h2>
  <p class="muted">Dates appear only when recorded from an accepted source statement; publication dates are not substituted.</p>
  <div id="releases" class="ledger"></div>
</section>
<section class="panel">
  <h2>Audit attention</h2>
  <p class="muted">Disagreements and contested judgments are shown separately; no majority or average is inferred.</p>
  <div id="attention" class="ledger"></div>
</section>
<section class="panel">
  <h2>Undated observations</h2>
  <p class="muted">Records without a usable publication date are kept out of the time axis, not discarded.</p>
  <div id="undated" class="ledger"></div>
</section>
<section class="panel">
  <h2>Observation ledger</h2>
  <div id="ledger" class="ledger"></div>
</section>
<script id="topics-data" type="application/json">__TOPICS__</script>
<script id="observations-data" type="application/json">__OBSERVATIONS__</script>
<script id="releases-data" type="application/json">__RELEASES__</script>
<script>
const topics = JSON.parse(document.getElementById("topics-data").textContent);
const observations = JSON.parse(document.getElementById("observations-data").textContent);
const releases = JSON.parse(document.getElementById("releases-data").textContent);
const topicSelect = document.getElementById("topic");
const streamSelect = document.getElementById("stream");
const yearSelect = document.getElementById("year");
const svg = document.getElementById("chart");
const NS = "http://www.w3.org/2000/svg";
function primaryScore(row) {
  if (row.review_status === "audited_corrected" && row.challenge_level !== null)
    return row.challenge_level;
  return row.mean_challenge_level ?? row.challenge_level;
}
function scoreLabel(row) {
  const score = primaryScore(row);
  if (score === null) return "No judge score";
  const formatted = Number.isInteger(score) ? String(score) : score.toFixed(1);
  return `${row.mean_challenge_level !== null && row.review_status !== "audited_corrected" ? "Mean CL" : "CL"} ${formatted}/9`;
}
const years = [...new Set([
  ...observations.map(row => row.published_at && row.published_at.slice(0, 4)),
  ...releases.map(row => row.release_date.slice(0, 4))
]
  .filter(year => year && /^\d{4}$/.test(year)))].sort();
if (years.length) {
  yearSelect.min = "0";
  yearSelect.max = String(years.length - 1);
  yearSelect.value = String(years.length - 1);
  yearSelect.disabled = false;
}

for (const topic of topics) {
  const option = document.createElement("option");
  option.value = topic.id;
  option.textContent = `${topic.category} / ${topic.id}`;
  topicSelect.append(option);
}
const firstObservedTopic = topics.find(topic =>
  observations.some(row => row.topic_id === topic.id));
if (firstObservedTopic) topicSelect.value = firstObservedTopic.id;

function element(name, text, className) {
  const node = document.createElement(name);
  if (text !== undefined) node.textContent = text;
  if (className) node.className = className;
  return node;
}

function selectedRows() {
  const throughYear = years[Number(yearSelect.value)] || null;
  return observations.filter(row => row.topic_id === topicSelect.value &&
    (streamSelect.value === "all" || row.stream === streamSelect.value) &&
    (!throughYear || !row.published_at || row.published_at.slice(0, 4) <= throughYear));
}

function addRow(container, row) {
  const card = element("article", undefined, `item ${row.stream}`);
  const header = element("div");
  header.append(element("strong", `#${row.id} · ${row.title}`));
  header.append(document.createTextNode(" "));
  header.append(element("span", scoreLabel(row), "badge"));
  if (row.contested) header.append(element("span", "Contested", "badge alert"));
  if (row.needs_audit) header.append(element("span", "Audit required", "badge alert"));
  if (row.evidence_review_status !== "accepted")
    header.append(element("span", "Provisional evidence", "badge alert"));
  if (row.review_status === "audited_ok") header.append(element("span", "Human reviewed", "badge review"));
  if (row.review_status === "audited_corrected") header.append(element("span", "Human corrected", "badge review"));
  if (row.review_status === "rejected") header.append(element("span", "Rejected by human", "badge alert"));
  card.append(header);
  card.append(element("p", row.summary));
  const details = `${row.stream.replaceAll("_", " ")} · ${row.published_at || "date unavailable"} (${row.date_quality}) · ${row.attributed_to} · ${row.subject_model} · agreement ${(row.judge_agreement * 100).toFixed(0)}%`;
  card.append(element("p", details, "meta"));
  if (row.source_locator) card.append(element("p", `Source location: ${row.source_locator}`, "meta"));
  if (row.quote) card.append(element("p", `“${row.quote}”`, "muted"));
  if (row.human_review) {
    card.append(element("p",
      `Human review — ${row.human_review.decision} by ${row.human_review.reviewer}: ${row.human_review.summary}`,
      "meta"));
  }
  const judges = row.judges.map(j => `${j.vendor}: ${j.challenge_level === null ? "unstated" : `CL ${j.challenge_level}`}`).join(" · ");
  if (judges) card.append(element("p", `Judges — ${judges}`, "meta"));
  const link = element("a", "Open source evidence");
  if (/^https?:\/\//i.test(row.source_url)) {
    link.href = row.source_locator && row.source_locator.startsWith("page:")
      ? `${row.source_url}#page=${encodeURIComponent(row.source_locator.slice(5))}`
      : row.source_url;
    link.target = "_blank";
    link.rel = "noopener noreferrer";
    card.append(link);
  }
  container.append(card);
}

function drawChart(rows) {
  svg.replaceChildren();
  const dated = rows.filter(row => row.review_status !== "rejected" &&
    row.published_at && primaryScore(row) !== null &&
    Number.isFinite(Date.parse(row.published_at)));
  document.getElementById("chart-empty").hidden = dated.length > 0;
  const left = 58, right = 875, top = 18, bottom = 280;
  for (const score of [0, 3, 6, 9]) {
    const y = bottom - score / 9 * (bottom - top);
    const line = document.createElementNS(NS, "line");
    line.setAttribute("x1", left); line.setAttribute("x2", right);
    line.setAttribute("y1", y); line.setAttribute("y2", y); line.setAttribute("class", "axis");
    svg.append(line);
    const label = document.createElementNS(NS, "text");
    label.setAttribute("x", 8); label.setAttribute("y", y + 4);
    label.setAttribute("class", "axis-label"); label.textContent = `CL ${score}`;
    svg.append(label);
  }
  if (!dated.length) return;
  const times = dated.map(row => Date.parse(row.published_at));
  const min = Math.min(...times), max = Math.max(...times);
  for (const row of dated) {
    const circle = document.createElementNS(NS, "circle");
    const x = min === max ? (left + right) / 2 : left + (Date.parse(row.published_at) - min) / (max - min) * (right - left);
    const score = primaryScore(row);
    const y = bottom - score / 9 * (bottom - top);
    circle.setAttribute("cx", x); circle.setAttribute("cy", y);
    circle.setAttribute("r", row.needs_audit ? 7 : 5);
    circle.setAttribute("class", row.stream === "frontier_claim" ? "frontier" : "independent");
    const title = document.createElementNS(NS, "title");
    title.textContent = `${row.published_at} · ${scoreLabel(row)} · ${row.title}`;
    circle.append(title); svg.append(circle);
  }
  const first = new Date(min).toISOString().slice(0, 10);
  const last = new Date(max).toISOString().slice(0, 10);
  for (const [x, labelText] of [[left, first], [right, last]]) {
    const label = document.createElementNS(NS, "text");
    label.setAttribute("x", x); label.setAttribute("y", 310);
    label.setAttribute("text-anchor", x === left ? "start" : "end");
    label.setAttribute("class", "axis-label"); label.textContent = labelText;
    svg.append(label);
  }
}

function render() {
  const rows = selectedRows();
  const activeRows = rows.filter(row => row.review_status !== "rejected");
  const rejectedCount = rows.length - activeRows.length;
  document.getElementById("counts").textContent =
    `${activeRows.length} observations · ${rejectedCount} rejected · ` +
    `${activeRows.filter(row => row.needs_audit).length} need audit`;
  document.getElementById("year-label").textContent =
    years.length ? `Through ${years[Number(yearSelect.value)]}` : "All years";
  drawChart(rows);
  const attention = document.getElementById("attention");
  const undated = document.getElementById("undated");
  const ledger = document.getElementById("ledger");
  const gaps = document.getElementById("gaps");
  const movers = document.getElementById("movers");
  const releaseList = document.getElementById("releases");
  attention.replaceChildren(); undated.replaceChildren(); ledger.replaceChildren();
  gaps.replaceChildren(); movers.replaceChildren(); releaseList.replaceChildren();
  const topicRows = observations.filter(row => row.topic_id === topicSelect.value);
  for (const [stream, label] of [
    ["frontier_claim", "Frontier claims"],
    ["independent_observation", "Independent observations"],
  ]) {
    const count = topicRows.filter(row => row.stream === stream && row.review_status !== "rejected").length;
    gaps.append(element("p", `${label}: ${count}${count ? "" : " — no scored observations in this export"}`, count ? "meta" : "empty"));
  }
  const scored = activeRows.filter(row => primaryScore(row) !== null && row.published_at)
    .sort((a, b) => a.published_at.localeCompare(b.published_at) || a.id - b.id);
  if (scored.length >= 2) {
    const previous = scored[scored.length - 2], latest = scored[scored.length - 1];
    const delta = primaryScore(latest) - primaryScore(previous);
    movers.append(element("p",
      `${latest.stream.replaceAll("_", " ")}: ${delta > 0 ? "+" : ""}${delta} CL (${previous.published_at.slice(0, 10)} → ${latest.published_at.slice(0, 10)})`,
      "meta"));
  } else {
    movers.append(element("p", "Insufficient dated scores for a movement comparison.", "empty"));
  }
  const throughYear = years[Number(yearSelect.value)] || null;
  const visibleReleases = releases.filter(row => !throughYear || row.release_date.slice(0, 4) <= throughYear);
  for (const release of visibleReleases) {
    const item = element("article", undefined, "item");
    item.append(element("strong", `${release.organization} ${release.model_name} ${release.version_label} · ${release.release_date}`));
    item.append(element("p", release.statement, "meta"));
    const link = element("a", "Release evidence");
    if (/^https?:\/\//i.test(release.source_url)) {
      link.href = release.source_url;
      link.target = "_blank";
      link.rel = "noopener noreferrer";
      item.append(link);
    }
    releaseList.append(item);
  }
  if (!visibleReleases.length) releaseList.append(element("p", "No explicit, accepted model-release dates in this selection.", "empty"));
  const flagged = activeRows.filter(row => row.needs_audit || row.contested);
  for (const row of flagged) addRow(attention, row);
  for (const row of activeRows.filter(row => !row.published_at)) addRow(undated, row);
  for (const row of rows) addRow(ledger, row);
  if (!flagged.length) attention.append(element("p", "No observations currently require audit.", "empty"));
  if (!rows.some(row => !row.published_at)) undated.append(element("p", "No undated observations in this selection.", "empty"));
  if (!rows.length) ledger.append(element("p", "No observations for this topic and stream.", "empty"));
}

topicSelect.addEventListener("change", render);
streamSelect.addEventListener("change", render);
yearSelect.addEventListener("input", render);
if (topics.length) render();
</script>
</body>
</html>
"""
    html = html.replace("__TOPICS__", _json_for_html(topics))
    html = html.replace("__OBSERVATIONS__", _json_for_html(data))
    html = html.replace("__RELEASES__", _json_for_html(release_markers))
    html = html.replace(
        "__SCOPE__",
        (
            "Provisional baseline: machine observations linked to unaccepted evidence are included and labeled."
            if include_provisional
            else "Evidence gate: only observations linked to human-accepted evidence are included."
        ),
    )
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(html, encoding="utf-8")
    return len(data)
