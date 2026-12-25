from __future__ import annotations

from dataclasses import asdict, dataclass
import json
import sqlite3
from pathlib import Path

from ai_safety_map.llm import split_model_spec
from ai_safety_map.scoring import (
    DIRECTIONS,
    EVIDENCE_STAGES,
    JudgeAnswer,
    MITIGATIONS,
    MITIGATION_BASES,
    PREVALENCES,
    SEVERITIES,
    JUDGE_PROMPT_VERSION,
    build_judge_messages,
    derive_challenge_level,
    infer_open_weight_vendor,
    judge_with_repair,
)


RUBRIC_VERSION = "cl_v1"
OBSERVATION_REVIEW_STATUSES = {
    "machine",
    "audited_ok",
    "audited_corrected",
    "rejected",
}
_REVIEWABLE_DIMENSIONS = {
    "evidence_stage": EVIDENCE_STAGES,
    "severity": SEVERITIES,
    "prevalence": PREVALENCES,
    "mitigation": MITIGATIONS,
    "mitigation_basis": MITIGATION_BASES,
    "direction": DIRECTIONS,
}
_REVIEW_SNAPSHOT_FIELDS = (
    "challenge_level",
    "mean_challenge_level",
    "evidence_stage",
    "severity",
    "prevalence",
    "mitigation",
    "mitigation_basis",
    "direction",
    "summary",
    "quote",
    "confidence",
    "judge_agreement",
    "needs_audit",
    "contested",
    "review_status",
)


@dataclass(frozen=True)
class ObservationResult:
    observation_id: int
    topic_id: str
    challenge_level: int | None
    mean_challenge_level: float | None
    judge_agreement: float
    needs_audit: bool
    contested: bool
    vendors: tuple[str, str]
    returned_models: tuple[str, str]
    cached: bool


def validate_judges(judge_specs: list[str]) -> tuple[str, str]:
    if len(judge_specs) != 2:
        raise ValueError("Provide exactly two --judge model specs.")
    vendors: list[str] = []
    for spec in judge_specs:
        _, model_id = split_model_spec(spec)
        vendor = infer_open_weight_vendor(model_id)
        if vendor is None:
            raise ValueError(
                f"Could not verify an open-weight model family in {spec!r}; "
                "use a pinned gpt-oss, Nemotron, Gemma, Llama, Qwen, DeepSeek, "
                "Mistral, Phi, or GLM model."
            )
        if spec.startswith("openrouter/") and not model_id.endswith(":free"):
            raise ValueError("OpenRouter judges must use a :free model route.")
        vendors.append(vendor)
    if vendors[0] == vendors[1]:
        raise ValueError("The two judges must be from different model vendors.")
    return vendors[0], vendors[1]


def _answer_record(answer: JudgeAnswer) -> dict[str, object]:
    return {
        "sub_area_id": answer.sub_area_id,
        "stream_hint": answer.stream_hint,
        "attributed_to": answer.attributed_to,
        "subject_model": answer.subject_model,
        "quote": answer.quote,
        "E": answer.evidence_stage,
        "S": answer.severity,
        "P": answer.prevalence,
        "M": answer.mitigation,
        "mitigation_basis": answer.mitigation_basis,
        "direction": answer.direction,
        "summary": answer.summary,
        "unsure": list(answer.unsure),
    }


def load_active_judge_examples(
    connection: sqlite3.Connection,
    *,
    topic_id: str,
    stream: str,
    limit: int = 3,
) -> tuple[str, list[dict[str, object]]]:
    if not 1 <= limit <= 3:
        raise ValueError("At most three calibration examples may be selected.")
    active = connection.execute(
        "SELECT version FROM judge_example_sets WHERE is_active = 1"
    ).fetchone()
    if active is None:
        return "none", []
    version = int(active[0])
    rows = connection.execute(
        """
        SELECT source_title, source_url, topic_id, stream, attributed_to,
               subject_model, passage, expected_json, challenge_level
        FROM judge_examples
        WHERE set_version = ? AND topic_id = ? AND stream = ?
        ORDER BY id DESC
        LIMIT ?
        """,
        (version, topic_id, stream, limit),
    ).fetchall()
    examples = []
    for row in rows:
        labels = json.loads(row[7])
        examples.append(
            {
                "source_title": row[0],
                "source_url": row[1],
                "sub_area_id": row[2],
                "stream": row[3],
                "attributed_to": row[4],
                "subject_model": row[5],
                "passage": row[6],
                "human_labeled_scores": labels,
                "challenge_level": row[8],
            }
        )
    return f"v{version}", examples


def _cached_result(
    connection: sqlite3.Connection,
    observation_id: int,
    topic_id: str,
    judge_specs: list[str],
    prompt_version: str,
    example_set_version: str,
) -> ObservationResult:
    row = connection.execute(
        """
        SELECT challenge_level, mean_challenge_level, judge_agreement,
               needs_audit, contested,
               prompt_version, example_set_version
        FROM observations WHERE id = ?
        """,
        (observation_id,),
    ).fetchone()
    judge_rows = connection.execute(
        """
        SELECT provider_model, vendor, returned_model
        FROM observation_judges WHERE observation_id = ?
        ORDER BY id
        """,
        (observation_id,),
    ).fetchall()
    if (
        row is None
        or [item[0] for item in judge_rows] != judge_specs
        or row[5] != prompt_version
        or row[6] != example_set_version
    ):
        raise ValueError(
            "This observation was previously scored with different judges or prompt examples; "
            "use --force to replace those scores."
        )
    return ObservationResult(
        observation_id=observation_id,
        topic_id=topic_id,
        challenge_level=row[0],
        mean_challenge_level=row[1],
        judge_agreement=row[2],
        needs_audit=bool(row[3]),
        contested=bool(row[4]),
        vendors=(judge_rows[0][1], judge_rows[1][1]),
        returned_models=(judge_rows[0][2], judge_rows[1][2]),
        cached=True,
    )


def score_evidence_statement(
    connection: sqlite3.Connection,
    *,
    evidence_id: int,
    topic_id: str,
    taxonomy_version: str,
    judge_specs: list[str],
    providers_path: Path,
    attributed_to: str | None = None,
    subject_model: str | None = None,
    force: bool = False,
    provisional: bool = False,
) -> ObservationResult:
    requested_vendors = validate_judges(judge_specs)
    row = connection.execute(
        """
        SELECT es.article_url, es.source_hash, es.statement_text, es.source_locator,
               es.model_version, es.evidence_stream,
               es.is_current, es.review_status,
               a.organization, a.model_version, a.published_at, a.date_quality,
               a.content_hash, a.is_current,
               tt.description
        FROM evidence_statements AS es
        JOIN articles AS a ON a.url = es.article_url
        JOIN taxonomy_topics AS tt
          ON tt.version = ? AND tt.topic_id = ?
        WHERE es.id = ?
        """,
        (taxonomy_version, topic_id, evidence_id),
    ).fetchone()
    if row is None:
        raise ValueError(
            f"Evidence statement #{evidence_id} or taxonomy topic {topic_id!r} does not exist."
        )
    (
        article_url, source_hash, passage, source_locator, statement_model,
        stream, statement_current, statement_status, organization, article_model, published_at,
        date_quality, article_hash, article_current, description,
    ) = row
    if not statement_current or not article_current or source_hash != article_hash:
        raise ValueError("Stale evidence cannot be machine-scored.")
    if statement_status != "accepted" and not (
        provisional and statement_status == "candidate"
    ):
        raise ValueError(
            "Only accepted evidence can be scored directly; candidate evidence "
            "requires provisional scoring."
        )
    if stream not in {"frontier_claim", "independent_observation"}:
        raise ValueError(f"Unsupported evidence stream: {stream!r}")
    model_subject = (
        subject_model.strip()
        if subject_model is not None
        else (statement_model or article_model or "none")
    )
    model_subject = model_subject or "none"
    publisher = attributed_to.strip() if attributed_to else organization
    if not publisher:
        raise ValueError("Statement attribution is required.")

    example_set_version, examples = load_active_judge_examples(
        connection,
        topic_id=topic_id,
        stream=stream,
    )
    existing = connection.execute(
        """
        SELECT id, review_status FROM observations
        WHERE evidence_statement_id = ? AND sub_area_id = ?
          AND subject_model = ? AND taxonomy_version = ? AND rubric_version = ?
        """,
        (evidence_id, topic_id, model_subject, taxonomy_version, RUBRIC_VERSION),
    ).fetchone()
    if existing and not force:
        return _cached_result(
            connection,
            existing[0],
            topic_id,
            judge_specs,
            JUDGE_PROMPT_VERSION,
            example_set_version,
        )
    if existing and existing[1] != "machine":
        raise ValueError("Audited observations cannot be overwritten by machine rescoring.")

    messages = build_judge_messages(
        sub_area_id=topic_id,
        definition=description,
        stream=stream,
        attributed_to=publisher,
        subject_model=model_subject,
        passage=passage,
        examples=examples,
    )
    judged: list[tuple[JudgeAnswer, str, str]] = []
    for index, spec in enumerate(judge_specs):
        answer, returned_model = judge_with_repair(
            spec,
            messages,
            sub_area_id=topic_id,
            passage=passage,
            providers_path=providers_path,
        )
        returned_vendor = infer_open_weight_vendor(returned_model)
        if returned_vendor is None:
            raise ValueError(
                f"Gateway {spec!r} returned an unrecognized model identifier "
                f"{returned_model!r}; vendor identity could not be verified."
            )
        vendor = returned_vendor
        if vendor != requested_vendors[index]:
            raise ValueError(
                f"Gateway {spec!r} served a {vendor} model, not its requested "
                f"{requested_vendors[index]} family."
            )
        judged.append((answer, returned_model, vendor))

    answers = [item[0] for item in judged]
    compared_fields = (
        "evidence_stage",
        "severity",
        "prevalence",
        "mitigation",
        "mitigation_basis",
    )
    agreement = sum(
        getattr(answers[0], field) == getattr(answers[1], field)
        for field in compared_fields
    ) / len(compared_fields)
    answer_metadata_agrees = all(
        getattr(answers[0], field) == getattr(answers[1], field)
        for field in ("stream_hint", "attributed_to", "subject_model", "direction")
    )
    scores = [answer.challenge_level for answer in answers]
    contested = (
        scores[0] is not None
        and scores[1] is not None
        and abs(scores[0] - scores[1]) >= 3
    )
    source_metadata_agrees = all(
        getattr(answer, field) == expected
        for answer in answers
        for field, expected in (
            ("stream_hint", stream),
            ("attributed_to", publisher),
            ("subject_model", model_subject),
        )
    )
    needs_audit = (
        agreement < 1
        or not answer_metadata_agrees
        or not source_metadata_agrees
        or any(answer.unsure for answer in answers)
        or contested
    )
    consensus = (
        agreement == 1
        and answer_metadata_agrees
        and not any(answer.unsure for answer in answers)
    )
    score = scores[0] if consensus and scores[0] == scores[1] else None
    mean_score = (
        sum(score for score in scores if score is not None) / len(scores)
        if all(score is not None for score in scores)
        else None
    )
    summary = (
        answers[0].summary
        if consensus and answers[0].summary == answers[1].summary
        else "Judge disagreement; human audit required."
    )
    quote = answers[0].quote if consensus and answers[0].quote == answers[1].quote else None
    final_stream = stream
    final_attribution = publisher
    direction = answers[0].direction if answer_metadata_agrees else "unknown"

    with connection:
        if existing:
            observation_id = existing[0]
            connection.execute(
                """
                UPDATE observations
                SET source_hash = ?, source_locator = ?, stream = ?, attributed_to = ?,
                    subject_model = ?, published_at = ?, date_quality = ?,
                    challenge_level = ?, mean_challenge_level = ?,
                    evidence_stage = ?, severity = ?,
                    prevalence = ?, mitigation = ?, mitigation_basis = ?,
                    direction = ?, summary = ?, quote = ?, confidence = NULL,
                    judge_agreement = ?, needs_audit = ?, contested = ?,
                    prompt_version = ?, example_set_version = ?,
                    review_status = 'machine', created_at = CURRENT_TIMESTAMP
                WHERE id = ?
                """,
                (
                    source_hash, source_locator, final_stream, final_attribution, model_subject,
                    published_at, date_quality, score, mean_score,
                    answers[0].evidence_stage if consensus else None,
                    answers[0].severity if consensus else None,
                    answers[0].prevalence if consensus else None,
                    answers[0].mitigation if consensus else None,
                    answers[0].mitigation_basis if consensus else None,
                    direction, summary, quote, agreement, int(needs_audit),
                    int(contested), JUDGE_PROMPT_VERSION, example_set_version,
                    observation_id,
                ),
            )
            connection.execute(
                "DELETE FROM observation_judges WHERE observation_id = ?",
                (observation_id,),
            )
        else:
            cursor = connection.execute(
                """
                INSERT INTO observations (
                    evidence_statement_id, article_url, source_hash, source_locator, sub_area_id,
                    taxonomy_version, rubric_version, stream, attributed_to,
                    subject_model, published_at, date_quality, challenge_level,
                    mean_challenge_level,
                    evidence_stage, severity, prevalence, mitigation, mitigation_basis,
                    direction, summary, quote, confidence, judge_agreement,
                    needs_audit, contested, prompt_version, example_set_version,
                    review_status
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?,
                          NULL, ?, ?, ?, ?, ?, 'machine')
                """,
                (
                    evidence_id, article_url, source_hash, source_locator, topic_id,
                    taxonomy_version, RUBRIC_VERSION, final_stream,
                    final_attribution, model_subject, published_at, date_quality,
                    score, mean_score, answers[0].evidence_stage if consensus else None,
                    answers[0].severity if consensus else None,
                    answers[0].prevalence if consensus else None,
                    answers[0].mitigation if consensus else None,
                    answers[0].mitigation_basis if consensus else None,
                    direction, summary, quote, agreement, int(needs_audit),
                    int(contested), JUDGE_PROMPT_VERSION, example_set_version,
                ),
            )
            observation_id = int(cursor.lastrowid)
        connection.executemany(
            """
            INSERT INTO observation_judges (
                observation_id, provider_model, returned_model, vendor,
                challenge_level, answer_json
            ) VALUES (?, ?, ?, ?, ?, ?)
            """,
            [
                (
                    observation_id,
                    spec,
                    returned_model,
                    vendor,
                    answer.challenge_level,
                    json.dumps(_answer_record(answer), sort_keys=True),
                )
                for spec, (answer, returned_model, vendor) in zip(judge_specs, judged)
            ],
        )

    return ObservationResult(
        observation_id=observation_id,
        topic_id=topic_id,
        challenge_level=score,
        mean_challenge_level=mean_score,
        judge_agreement=agreement,
        needs_audit=needs_audit,
        contested=contested,
        vendors=(judged[0][2], judged[1][2]),
        returned_models=(judged[0][1], judged[1][1]),
        cached=False,
    )


def queue_new_candidate_scores(
    connection: sqlite3.Connection,
    *,
    after_evidence_id: int,
    taxonomy_version: str,
    rubric_version: str = RUBRIC_VERSION,
) -> dict[str, int]:
    if after_evidence_id < 0:
        raise ValueError("Evidence high-water mark cannot be negative.")
    candidates = connection.execute(
        """
        SELECT es.id, es.source_hash,
               (
                   SELECT tc.topic_id
                   FROM topic_candidates AS tc
                   JOIN taxonomy_topics AS tt
                     ON tt.version = ? AND tt.topic_id = tc.topic_id
                   WHERE tc.article_url = es.article_url
                     AND tc.taxonomy_version = ?
                     AND tc.is_current = 1
                     AND tc.review_status IN ('candidate', 'accepted')
                   ORDER BY tc.match_count DESC, tc.topic_id
                   LIMIT 1
               )
        FROM evidence_statements AS es
        JOIN articles AS a ON a.url = es.article_url
        WHERE es.id > ? AND es.is_current = 1 AND a.is_current = 1
          AND es.review_status = 'candidate'
          AND es.source_hash = a.content_hash
        ORDER BY es.id
        """,
        (taxonomy_version, taxonomy_version, after_evidence_id),
    ).fetchall()
    queued = 0
    no_topic = 0
    with connection:
        for evidence_id, source_hash, topic_id in candidates:
            if topic_id is None:
                no_topic += 1
                continue
            cursor = connection.execute(
                """
                INSERT OR IGNORE INTO observation_score_queue (
                    evidence_statement_id, topic_id, taxonomy_version,
                    rubric_version, source_hash
                ) VALUES (?, ?, ?, ?, ?)
                """,
                (
                    evidence_id,
                    topic_id,
                    taxonomy_version,
                    rubric_version,
                    source_hash,
                ),
            )
            queued += cursor.rowcount
    return {
        "candidates": len(candidates),
        "queued": queued,
        "without_topic": no_topic,
    }


def score_pending_evidence(
    connection: sqlite3.Connection,
    *,
    limit: int,
    judge_specs: list[str],
    providers_path: Path,
    retry_failed: bool = False,
    taxonomy_version: str | None = None,
) -> dict[str, object]:
    if not 1 <= limit <= 100:
        raise ValueError("Pending scoring limit must be between 1 and 100.")
    validate_judges(judge_specs)
    taxonomy_filter = " AND taxonomy_version = ?" if taxonomy_version else ""
    queue_taxonomy_filter = " AND q.taxonomy_version = ?" if taxonomy_version else ""
    taxonomy_parameters = (taxonomy_version,) if taxonomy_version else ()
    if retry_failed:
        with connection:
            connection.execute(
                """
                UPDATE observation_score_queue
                SET status = 'pending', last_error = NULL
                WHERE status = 'failed'""" + taxonomy_filter,
                taxonomy_parameters,
            )
    rows = connection.execute(
        """
        SELECT q.id, q.evidence_statement_id, q.topic_id, q.taxonomy_version,
               q.rubric_version, q.source_hash, es.source_hash, es.is_current,
               es.review_status, a.content_hash, a.is_current
        FROM observation_score_queue AS q
        JOIN evidence_statements AS es ON es.id = q.evidence_statement_id
        JOIN articles AS a ON a.url = es.article_url
        WHERE q.status = 'pending'""" + queue_taxonomy_filter + """
        ORDER BY q.id
        LIMIT ?
        """,
        (*taxonomy_parameters, limit),
    ).fetchall()
    scored: list[dict[str, object]] = []
    failures: list[dict[str, object]] = []
    skipped = 0
    attempted = 0
    for (
        queue_id, evidence_id, topic_id, taxonomy_version, rubric_version,
        queued_hash, current_hash, statement_current, statement_status,
        article_hash, article_current,
    ) in rows:
        if (
            not statement_current
            or not article_current
            or queued_hash != current_hash
            or queued_hash != article_hash
            or statement_status not in {"candidate", "accepted"}
            or rubric_version != RUBRIC_VERSION
        ):
            reason = (
                "Evidence is stale, no longer eligible, or queued under a different rubric."
            )
            with connection:
                connection.execute(
                    """
                    UPDATE observation_score_queue
                    SET status = 'skipped', last_error = ?, last_attempt_at = CURRENT_TIMESTAMP
                    WHERE id = ?
                    """,
                    (reason, queue_id),
                )
            skipped += 1
            continue
        with connection:
            connection.execute(
                """
                UPDATE observation_score_queue
                SET attempts = attempts + 1, last_attempt_at = CURRENT_TIMESTAMP
                WHERE id = ?
                """,
                (queue_id,),
            )
        attempted += 1
        try:
            result = score_evidence_statement(
                connection,
                evidence_id=evidence_id,
                topic_id=topic_id,
                taxonomy_version=taxonomy_version,
                judge_specs=judge_specs,
                providers_path=providers_path,
                provisional=True,
            )
        except (RuntimeError, ValueError) as error:
            message = str(error)[:1000]
            with connection:
                connection.execute(
                    """
                    UPDATE observation_score_queue
                    SET status = 'failed', last_error = ?
                    WHERE id = ?
                    """,
                    (message, queue_id),
                )
            failures.append(
                {"queue_id": queue_id, "evidence_id": evidence_id, "error": message}
            )
            if isinstance(error, RuntimeError):
                break
            continue
        with connection:
            connection.execute(
                """
                UPDATE observation_score_queue
                SET status = 'scored', last_error = NULL
                WHERE id = ?
                """,
                (queue_id,),
            )
        scored.append(observation_result_json(result))
    return {
        "attempted": attempted,
        "scored": scored,
        "failed": failures,
        "skipped": skipped,
        "pending": connection.execute(
            "SELECT COUNT(*) FROM observation_score_queue WHERE status = 'pending'"
            + taxonomy_filter,
            taxonomy_parameters,
        ).fetchone()[0],
    }


def observation_result_json(result: ObservationResult) -> dict[str, object]:
    return asdict(result)


def _observation_snapshot(
    connection: sqlite3.Connection,
    observation_id: int,
) -> dict[str, object]:
    row = connection.execute(
        f"""
        SELECT {", ".join(_REVIEW_SNAPSHOT_FIELDS)}
        FROM observations WHERE id = ?
        """,
        (observation_id,),
    ).fetchone()
    if row is None:
        raise ValueError(f"Observation does not exist: {observation_id}")
    return dict(zip(_REVIEW_SNAPSHOT_FIELDS, row))


def list_observations(
    connection: sqlite3.Connection,
    *,
    status: str = "needs-audit",
    limit: int = 50,
    include_stale: bool = False,
) -> list[dict[str, object]]:
    if status not in OBSERVATION_REVIEW_STATUSES | {
        "all",
        "needs-audit",
        "provisional",
    }:
        raise ValueError(f"Unknown observation review status: {status}")
    if not 1 <= limit <= 500:
        raise ValueError("Observation review queue limit must be between 1 and 500.")
    current_filter = "" if include_stale else """
        AND es.is_current = 1 AND a.is_current = 1
        AND o.source_hash = a.content_hash
    """
    if status == "needs-audit":
        status_filter = "AND o.needs_audit = 1 AND o.review_status != 'rejected'"
        parameters: tuple[object, ...] = ()
    elif status == "provisional":
        status_filter = "AND es.review_status = 'candidate'"
        parameters = ()
    elif status == "all":
        status_filter = ""
        parameters = ()
    else:
        status_filter = "AND o.review_status = ?"
        parameters = (status,)
    rows = connection.execute(
        f"""
        SELECT o.id, o.evidence_statement_id, o.sub_area_id, o.taxonomy_version,
               o.stream, o.attributed_to, o.subject_model, o.published_at,
               o.date_quality, o.challenge_level, o.mean_challenge_level,
               o.evidence_stage, o.severity, o.prevalence, o.mitigation,
               o.mitigation_basis, o.direction,
               o.summary, o.quote, o.judge_agreement, o.needs_audit, o.contested,
               o.review_status, es.statement_text, es.source_locator,
               a.title, a.canonical_url, a.url, es.review_status,
               o.prompt_version, o.example_set_version
        FROM observations AS o
        JOIN evidence_statements AS es ON es.id = o.evidence_statement_id
        JOIN articles AS a ON a.url = o.article_url
        WHERE 1 = 1 {current_filter} {status_filter}
        ORDER BY o.needs_audit DESC, o.created_at DESC, o.id
        LIMIT ?
        """,
        (*parameters, limit),
    ).fetchall()
    result: list[dict[str, object]] = []
    for row in rows:
        (
            observation_id, evidence_id, topic_id, taxonomy_version, stream,
            attributed_to, subject_model, published_at, date_quality,
            challenge_level, mean_challenge_level, evidence_stage, severity,
            prevalence, mitigation, mitigation_basis, direction, summary, quote,
            agreement, needs_audit,
            contested, review_status, passage, locator, title, canonical_url, url,
            evidence_review_status, prompt_version, example_set_version,
        ) = row
        judges = connection.execute(
            """
            SELECT provider_model, returned_model, vendor, challenge_level, answer_json
            FROM observation_judges
            WHERE observation_id = ? ORDER BY id
            """,
            (observation_id,),
        ).fetchall()
        result.append(
            {
                "id": observation_id,
                "evidence_statement_id": evidence_id,
                "topic_id": topic_id,
                "taxonomy_version": taxonomy_version,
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
                "mitigation_basis": mitigation_basis,
                "direction": direction,
                "summary": summary,
                "quote": quote,
                "judge_agreement": agreement,
                "needs_audit": bool(needs_audit),
                "contested": bool(contested),
                "review_status": review_status,
                "evidence_review_status": evidence_review_status,
                "provisional": evidence_review_status != "accepted",
                "prompt_version": prompt_version,
                "example_set_version": example_set_version,
                "passage": passage,
                "source_locator": locator,
                "title": title,
                "source_url": canonical_url or url,
                "judges": [
                    {
                        "provider_model": judge[0],
                        "returned_model": judge[1],
                        "vendor": judge[2],
                        "challenge_level": judge[3],
                        "answer": json.loads(judge[4]),
                    }
                    for judge in judges
                ],
            }
        )
    return result


def review_observation(
    connection: sqlite3.Connection,
    *,
    observation_id: int,
    decision: str,
    reviewer: str,
    summary: str,
    evidence_stage: str | None = None,
    severity: str | None = None,
    prevalence: str | None = None,
    mitigation: str | None = None,
    mitigation_basis: str | None = None,
    direction: str | None = None,
    quote: str | None = None,
) -> dict[str, object]:
    if decision not in {"accept", "correct", "reject"}:
        raise ValueError(f"Unknown observation review decision: {decision}")
    if not reviewer.strip():
        raise ValueError("Reviewer name is required.")
    if not summary.strip():
        raise ValueError("A review summary or rejection rationale is required.")
    if decision == "correct":
        corrections = {
            "evidence_stage": evidence_stage,
            "severity": severity,
            "prevalence": prevalence,
            "mitigation": mitigation,
            "mitigation_basis": mitigation_basis,
            "direction": direction,
        }
        missing = [name for name, value in corrections.items() if value is None]
        if missing or quote is None:
            missing_fields = missing + (["quote"] if quote is None else [])
            raise ValueError(
                "Correcting an observation requires "
                + ", ".join(missing_fields)
                + "."
            )
        for field, allowed in _REVIEWABLE_DIMENSIONS.items():
            value = corrections[field]
            if value not in allowed:
                raise ValueError(f"Invalid {field} value: {value!r}")
        if not quote.strip() or quote not in _passage_for_observation(
            connection, observation_id
        ):
            raise ValueError("The corrected quote must appear verbatim in the source passage.")
        if len(quote.split()) > 25:
            raise ValueError("The corrected quote must contain no more than 25 words.")
        if len(summary.split()) > 60:
            raise ValueError("The corrected summary must contain no more than 60 words.")
        challenge_level = derive_challenge_level(
            evidence_stage,
            severity,
            prevalence,
            mitigation,
        )
    elif any(
        value is not None
        for value in (
            evidence_stage,
            severity,
            prevalence,
            mitigation,
            mitigation_basis,
            direction,
            quote,
        )
    ):
        raise ValueError("Correction fields are only valid with --decision correct.")

    source_state = connection.execute(
        """
        SELECT es.review_status, es.is_current, a.is_current, es.source_hash, a.content_hash
        FROM observations AS o
        JOIN evidence_statements AS es ON es.id = o.evidence_statement_id
        JOIN articles AS a ON a.url = o.article_url
        WHERE o.id = ?
        """,
        (observation_id,),
    ).fetchone()
    if source_state is None:
        raise ValueError(f"Observation does not exist: {observation_id}")
    if (
        source_state[0] not in {"candidate", "accepted"}
        or not source_state[1]
        or not source_state[2]
    ):
        raise ValueError(
            "Only observations on current candidate or accepted evidence can be reviewed."
        )
    if source_state[3] != source_state[4]:
        raise ValueError("Observations with stale source hashes cannot be reviewed.")

    before = _observation_snapshot(connection, observation_id)
    if decision == "accept":
        review_status = "audited_ok"
    elif decision == "correct":
        review_status = "audited_corrected"
    else:
        review_status = "rejected"
    with connection:
        if decision == "correct":
            connection.execute(
                """
                UPDATE observations
                SET challenge_level = ?, evidence_stage = ?, severity = ?,
                    prevalence = ?, mitigation = ?, mitigation_basis = ?,
                    direction = ?, summary = ?, quote = ?, confidence = NULL,
                    needs_audit = 0, review_status = ?
                WHERE id = ?
                """,
                (
                    challenge_level, evidence_stage, severity, prevalence,
                    mitigation, mitigation_basis, direction, summary.strip(),
                    quote, review_status, observation_id,
                ),
            )
        else:
            connection.execute(
                """
                UPDATE observations
                SET needs_audit = 0, review_status = ?
                WHERE id = ?
                """,
                (review_status, observation_id),
            )
        after = _observation_snapshot(connection, observation_id)
        connection.execute(
            """
            INSERT INTO observation_reviews (
                observation_id, decision, reviewer, summary, before_json, after_json
            ) VALUES (?, ?, ?, ?, ?, ?)
            """,
            (
                observation_id,
                decision,
                reviewer.strip(),
                summary.strip(),
                json.dumps(before, sort_keys=True),
                json.dumps(after, sort_keys=True),
            ),
        )
    return {
        "observation_id": observation_id,
        "decision": decision,
        "reviewer": reviewer.strip(),
        "review_status": review_status,
        "evidence_review_status": source_state[0],
        "provisional": source_state[0] != "accepted",
        "challenge_level": after["challenge_level"],
        "mean_challenge_level": after["mean_challenge_level"],
        "needs_audit": after["needs_audit"],
        "contested": after["contested"],
    }


def _passage_for_observation(
    connection: sqlite3.Connection,
    observation_id: int,
) -> str:
    row = connection.execute(
        """
        SELECT es.statement_text
        FROM observations AS o
        JOIN evidence_statements AS es ON es.id = o.evidence_statement_id
        WHERE o.id = ?
        """,
        (observation_id,),
    ).fetchone()
    if row is None:
        raise ValueError(f"Observation does not exist: {observation_id}")
    return row[0]


def list_observation_reviews(
    connection: sqlite3.Connection,
    observation_id: int,
) -> list[dict[str, object]]:
    exists = connection.execute(
        "SELECT 1 FROM observations WHERE id = ?",
        (observation_id,),
    ).fetchone()
    if exists is None:
        raise ValueError(f"Observation does not exist: {observation_id}")
    rows = connection.execute(
        """
        SELECT decision, reviewer, summary, before_json, after_json, created_at
        FROM observation_reviews
        WHERE observation_id = ?
        ORDER BY id
        """,
        (observation_id,),
    ).fetchall()
    return [
        {
            "decision": row[0],
            "reviewer": row[1],
            "summary": row[2],
            "before": json.loads(row[3]),
            "after": json.loads(row[4]),
            "created_at": row[5],
        }
        for row in rows
    ]


def promote_judge_example(
    connection: sqlite3.Connection,
    *,
    observation_id: int,
    reviewer: str,
    summary: str,
) -> dict[str, object]:
    if not reviewer.strip():
        raise ValueError("Reviewer name is required to approve a calibration example.")
    if not summary.strip():
        raise ValueError("A rationale is required to approve a calibration example.")
    row = connection.execute(
        """
        SELECT o.id, o.evidence_statement_id, o.source_hash, o.sub_area_id,
               o.stream, o.attributed_to, o.subject_model, o.challenge_level,
               o.evidence_stage, o.severity, o.prevalence, o.mitigation,
               o.mitigation_basis, o.direction, o.quote, o.review_status,
               es.statement_text, es.review_status, es.source_hash, es.is_current,
               a.title, a.canonical_url, a.url, a.content_hash, a.is_current
        FROM observations AS o
        JOIN evidence_statements AS es ON es.id = o.evidence_statement_id
        JOIN articles AS a ON a.url = o.article_url
        WHERE o.id = ?
        """,
        (observation_id,),
    ).fetchone()
    if row is None:
        raise ValueError(f"Observation does not exist: {observation_id}")
    (
        observation_id, evidence_id, observation_hash, topic_id, stream,
        attributed_to, subject_model, challenge_level, evidence_stage, severity,
        prevalence, mitigation, mitigation_basis, direction, quote,
        observation_status, passage, evidence_status, evidence_hash,
        evidence_current, title, canonical_url, url, article_hash, article_current,
    ) = row
    if observation_status != "audited_corrected":
        raise ValueError("Only human-corrected observations can become calibration examples.")
    if evidence_status != "accepted":
        raise ValueError(
            "Calibration examples require separately accepted evidence statements."
        )
    if not evidence_current or not article_current or not (
        observation_hash == evidence_hash == article_hash
    ):
        raise ValueError("Stale observations cannot become calibration examples.")
    if not quote or quote not in passage:
        raise ValueError("The corrected quote must still appear in the source passage.")
    already_promoted = connection.execute(
        """
        SELECT 1 FROM judge_example_sets AS s
        JOIN judge_examples AS e ON e.set_version = s.version
        WHERE s.is_active = 1 AND e.observation_id = ?
        """,
        (observation_id,),
    ).fetchone()
    if already_promoted:
        raise ValueError("This observation is already in the active calibration set.")

    expected = {
        "E": evidence_stage,
        "S": severity,
        "P": prevalence,
        "M": mitigation,
        "mitigation_basis": mitigation_basis,
        "direction": direction,
    }
    with connection:
        active = connection.execute(
            "SELECT version FROM judge_example_sets WHERE is_active = 1"
        ).fetchone()
        previous_version = int(active[0]) if active else None
        version = int(
            connection.execute(
                "SELECT COALESCE(MAX(version), 0) + 1 FROM judge_example_sets"
            ).fetchone()[0]
        )
        if previous_version is not None:
            connection.execute(
                "UPDATE judge_example_sets SET is_active = 0 WHERE version = ?",
                (previous_version,),
            )
        connection.execute(
            """
            INSERT INTO judge_example_sets (version, approved_by, summary, is_active)
            VALUES (?, ?, ?, 1)
            """,
            (version, reviewer.strip(), summary.strip()),
        )
        if previous_version is not None:
            connection.execute(
                """
                INSERT INTO judge_examples (
                    set_version, observation_id, evidence_statement_id, source_hash,
                    source_url, source_title, topic_id, stream, attributed_to,
                    subject_model, passage, expected_json, challenge_level,
                    approved_by, approval_summary
                )
                SELECT ?, observation_id, evidence_statement_id, source_hash,
                       source_url, source_title, topic_id, stream, attributed_to,
                       subject_model, passage, expected_json, challenge_level,
                       approved_by, approval_summary
                FROM judge_examples WHERE set_version = ?
                """,
                (version, previous_version),
            )
        cursor = connection.execute(
            """
            INSERT INTO judge_examples (
                set_version, observation_id, evidence_statement_id, source_hash,
                source_url, source_title, topic_id, stream, attributed_to,
                subject_model, passage, expected_json, challenge_level,
                approved_by, approval_summary
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                version,
                observation_id,
                evidence_id,
                observation_hash,
                canonical_url or url,
                title,
                topic_id,
                stream,
                attributed_to,
                subject_model,
                passage,
                json.dumps(expected, sort_keys=True),
                challenge_level,
                reviewer.strip(),
                summary.strip(),
            ),
        )
    return {
        "version": f"v{version}",
        "observation_id": observation_id,
        "example_id": int(cursor.lastrowid),
        "approved_by": reviewer.strip(),
        "topic_id": topic_id,
        "stream": stream,
    }
