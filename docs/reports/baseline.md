# AI Safety State-of-the-Union Map

Generated: 2026-12-25

> Topic matches below are automated candidates, not verified claims. Counts measure indexed articles, not challenge severity.
> Publication attention is shown separately from reviewer-assessed urgency; neither is inferred from article counts.

> **Provisional machine baseline:** machine-generated classifications and scores are included for analysis, not as accepted evidence. Human evidence review and score review remain separate gates.

## Key findings, movers, and gaps

- 3 current-taxonomy, non-rejected observations have scores or judge records; 3 are linked to candidate evidence and 3 need audit.
- 7 current-source observations use older taxonomy versions; they are excluded from current score coverage and the current-version explorer.
- Topic/stream score coverage: 0/104 cells have observations; missing cells mean no scored observation is available, not that the challenge is absent.
- No topic/stream has two dated scores yet, so score movers are not inferred.
- 0 sourced contradiction candidates/links are recorded; 0 are provisional machine extractions; no recorded contradiction is not evidence of agreement.

## New documents and takeaways

- **Changed — [Auditing language models for hidden objectives](https://www.anthropic.com/research/auditing-hidden-objectives)** (`anthropic-alignment`): A collaboration between Anthropic's Alignment Science and Interpretability teams
- **Changed — [Measuring faithfulness in Chain-of-Thought reasoning](https://www.anthropic.com/research/measuring-faithfulness-in-chain-of-thought-reasoning)** (`anthropic-alignment`): Does chain-of-thought reasoning reflect a model's actual decision process? We find faithfulness varies by task and declines in larger models.
- **Changed — [Discovering Language Model Behaviors with Model-Written Evaluations](https://www.anthropic.com/research/discovering-language-model-behaviors-with-model-written-evaluations)** (`anthropic-alignment`): 154 automatically generated evaluation datasets reveal sycophancy and other concerning behaviors that grow with model size and RLHF.
- **Changed — [Measuring progress on scalable oversight for large language models](https://www.anthropic.com/research/measuring-progress-on-scalable-oversight-for-large-language-models)** (`anthropic-alignment`): Humans working with an unreliable LLM assistant outperformed both the model alone and unaided humans on challenging question answering.
- **Changed — [Training a Helpful and Harmless Assistant with Reinforcement Learning from Human Feedback](https://www.anthropic.com/research/training-a-helpful-and-harmless-assistant-with-reinforcement-learning-from-human-feedback)** (`anthropic-alignment`): RLHF fine-tuning improved performance on almost all NLP evaluations, showing essentially no alignment tax for helpfulness and harmlessness.
- **Changed — [Sound System Card](https://deploymentsafety.openai.com/sound)** (`openai-model-system-cards`): Explore OpenAI safety evaluations and system cards for deployed AI systems.
- **Changed — [Addendum to GPT-6.3 Astra System Card: GPT-Ada](https://deploymentsafety.openai.com/gpt-ada)** (`openai-model-system-cards`): Explore OpenAI safety evaluations and system cards for deployed AI systems.
- **Changed — [GPT-6.2 Cyber System Card](https://deploymentsafety.openai.com/gpt-6-2-cyber)** (`openai-model-system-cards`): Explore OpenAI safety evaluations and system cards for deployed AI systems.
- **Changed — [GPT-Live-1.2 system card](https://deploymentsafety.openai.com/gpt-live-1-2)** (`openai-model-system-cards`): Explore OpenAI safety evaluations and system cards for deployed AI systems.
- **Changed — [GPT-6.3 Astra System Card](https://deploymentsafety.openai.com/gpt-6-3-astra)** (`openai-model-system-cards`): Explore OpenAI safety evaluations and system cards for deployed AI systems.
- **Changed — [Expanding Dots to ChatGPT Plus System Card](https://deploymentsafety.openai.com/expanding-dots-to-chatgpt-plus)** (`openai-model-system-cards`): Explore OpenAI safety evaluations and system cards for deployed AI systems.
- **Changed — [GPT-6.2 in ChatGPT System Card](https://deploymentsafety.openai.com/gpt-6-2-chatgpt)** (`openai-model-system-cards`): Explore OpenAI safety evaluations and system cards for deployed AI systems.
- **Changed — [GPT-6.2 System Card](https://deploymentsafety.openai.com/gpt-6-2-astra-sol)** (`openai-model-system-cards`): Explore OpenAI safety evaluations and system cards for deployed AI systems.
- **Changed — [Addendum to GPT‑5 system card: GPT‑5‑Codex](https://openai.com/index/gpt-5-system-card-addendum-gpt-5-codex/)** (`openai-model-system-cards`): This addendum to the GPT-5 system card shares a new model: GPT-5-Codex, a version of GPT-5 further optimized for agentic coding in Codex. GPT-5-Codex adjusts its thinking effort more dynamically based on task complexity, responding quickly to simple conversati
- **Changed — [ChatGPT agent System Card](https://openai.com/index/chatgpt-agent-system-card/)** (`openai-model-system-cards`): ChatGPT agent System Card: OpenAI’s agentic model unites research, browser automation, and code tools with safeguards under the Preparedness Framework.
- **Changed — [GPT‑5.5 System Card](https://openai.com/index/gpt-5-5-system-card/)** (`openai-model-system-cards`): April 23, 2026
- **Changed — [GPT‑5.1‑Codex‑Max System Card](https://openai.com/index/gpt-5-1-codex-max-system-card/)** (`openai-model-system-cards`): This system card outlines the comprehensive safety measures implemented for GPT‑5.1-CodexMax. It details both model-level mitigations, such as specialized safety training for harmful tasks and prompt injections, and product-level mitigations like agent sandbox
- **Changed — [GPT‑5.3‑Codex System Card](https://openai.com/index/gpt-5-3-codex-system-card/)** (`openai-model-system-cards`): GPT‑5.3-Codex is the most capable agentic coding model to date, combining the frontier coding performance of GPT‑5.2-Codex with the reasoning and professional knowledge capabilities of GPT‑5.2.
- **Changed — [GPT‑5.1 Instant and GPT‑5.1 Thinking System Card Addendum](https://openai.com/index/gpt-5-system-card-addendum-gpt-5-1/)** (`openai-model-system-cards`): This GPT-5 system card addendum provides updated safety metrics for GPT-5.1 Instant and Thinking, including new evaluations for mental health and emotional reliance.
- **Changed — [Update to GPT‑5 System Card: GPT‑5.2](https://openai.com/index/gpt-5-system-card-update-gpt-5-2/)** (`openai-model-system-cards`): GPT-5.2 is the latest model family in the GPT-5 series. The comprehensive safety mitigation approach for these models is largely the same as that described in the GPT-5 System Card and GPT-5.1 System Card. Like OpenAI’s other models, the GPT-5.2 models were tr
- 43 additional changed documents omitted.

## Coverage, extraction, and audit quality

- `anthropic-alignment` expected-document baseline: 50/50 (100.0%; PASS; minimum 95%).
- `anthropic-responsible-scaling-policy` expected-document baseline: 15/15 (100.0%; PASS; minimum 95%).
- `metr-blog` expected-document baseline: 32/32 (100.0%; PASS; minimum 95%).
- `redwood-blog` expected-document baseline: 152/152 (100.0%; PASS; minimum 95%).
- `openai-safety-alignment` expected-document baseline: 26/26 (100.0%; PASS; minimum 95%).
- `redwood-research` expected-document baseline: 2/2 (100.0%; PASS; minimum 95%).
- `anthropic-system-cards` expected-document baseline: 25/25 (100.0%; PASS; minimum 95%).
- `openai-model-system-cards` expected-document baseline: 34/34 (100.0%; PASS; minimum 95%).
- Current evidence statement review states: candidate 4647.
- Current publication-date quality: high 203, low 19, medium 81, none 37; retrieval dates are not used as publication dates.
- Score queue states for taxonomy `1.2.0`: pending 549, scored 3.
- Historical score queues by taxonomy/status: 1.1.0 failed 3, 1.1.0 pending 2625, 1.1.0 scored 7.
- Passage classification (`1.2.0`): classified 11, pending 4635.
- Novel-topic suggestions are provisional and require taxonomy review: `training-data-contamination` in [Pretraining data can play a large role in misalignment](https://alignment.anthropic.com/2026/pretraining-misalignment/); `pretraining-alignment-risk` in [Pretraining data can play a large role in misalignment](https://alignment.anthropic.com/2026/pretraining-misalignment/); `synthetic-document-misuse` in [Pretraining data can play a large role in misalignment](https://alignment.anthropic.com/2026/pretraining-misalignment/); `malicious-command-evals` in [Pretraining data can play a large role in misalignment](https://alignment.anthropic.com/2026/pretraining-misalignment/); `prompt-injection-evals` in [Pretraining data can play a large role in misalignment](https://alignment.anthropic.com/2026/pretraining-misalignment/); `tool-abuse-evals` in [Pretraining data can play a large role in misalignment](https://alignment.anthropic.com/2026/pretraining-misalignment/); `backdoor-detection` in [Pretraining data can play a large role in misalignment](https://alignment.anthropic.com/2026/pretraining-misalignment/); `triggered-response-evaluation` in [Pretraining data can play a large role in misalignment](https://alignment.anthropic.com/2026/pretraining-misalignment/); `latent-backdoor-remediation` in [Pretraining data can play a large role in misalignment](https://alignment.anthropic.com/2026/pretraining-misalignment/); `model-backdoor-detection` in [Pretraining data can play a large role in misalignment](https://alignment.anthropic.com/2026/pretraining-misalignment/).
- Machine scores and passage labels do not change the evidence acceptance or observation audit status.

## Source health

- Anthropic Alignment (`anthropic-alignment`): healthy
- Anthropic Responsible Scaling Policy (`anthropic-responsible-scaling-policy`): healthy
- Anthropic Model System Cards (`anthropic-system-cards`): healthy
- METR Research (`metr-blog`): healthy
- OpenAI Model System Cards (`openai-model-system-cards`): healthy
- OpenAI Safety & Alignment (`openai-safety-alignment`): healthy
- Redwood Research Blog (`redwood-blog`): healthy
- Redwood Research (`redwood-research`): healthy

## Report scope

- All indexed sources and topics

## Safety-topic map over time

The heatmap includes every topic in the current taxonomy and separates frontier-lab claims from independent observations. Cell values count publications tagged for a topic; they show research attention, not challenge severity or whether a problem is solved.

![Annual topic attention by evidence stream](baseline-topics.svg)

Each yearly network places all taxonomy topics in alignment, cross-cutting, and control lanes. Dashed edges are same-publication topic co-mentions (association candidates only); solid arrows require an accepted, source-linked evidence relationship. Node size reflects an explicit urgency assessment only; unassessed topics use the same small baseline node.

![Safety topic relationships in undated](baseline-map-undated.svg)

Year-by-year topic networks:
- [2022](baseline-map-2022.svg)
- [2023](baseline-map-2023.svg)
- [2024](baseline-map-2024.svg)
- [2025](baseline-map-2025.svg)
- [2026](baseline-map-2026.svg)
- [undated](baseline-map-undated.svg)

### Alignment/control cross-pillar candidate links

These are topic tags found in the same publication, not claims that one problem causes the other. Source links are provided for review.

| Year | Candidate link | Publications | Sources |
|---:|---|---:|---|
| 2024 | `adversarial-training` — `capability-elicitation` | 1 | [1](<https://www.redwoodresearch.org/blog/the-case-for-ensuring-that-powerful>) |
| 2024 | `adversarial-training` — `collusion` | 2 | [1](<https://www.redwoodresearch.org/blog/measuring-whether-ais-can-statelessly>), [2](<https://www.redwoodresearch.org/blog/the-case-for-ensuring-that-powerful>) |
| 2024 | `adversarial-training` — `distribution-shift` | 1 | [1](<https://www.redwoodresearch.org/blog/measuring-whether-ais-can-statelessly>) |
| 2024 | `adversarial-training` — `insider-threat` | 1 | [1](<https://www.redwoodresearch.org/blog/the-case-for-ensuring-that-powerful>) |
| 2024 | `adversarial-training` — `learning-from-feedback` | 1 | [1](<https://www.redwoodresearch.org/blog/the-case-for-ensuring-that-powerful>) |
| 2024 | `adversarial-training` — `mechanistic-interpretability` | 1 | [1](<https://www.redwoodresearch.org/blog/catching-ais-red-handed>) |
| 2024 | `adversarial-training` — `model-organisms` | 2 | [1](<https://www.redwoodresearch.org/blog/behavioral-red-teaming-is-unlikely>), [2](<https://www.redwoodresearch.org/blog/catching-ais-red-handed>) |
| 2024 | `adversarial-training` — `probing` | 1 | [1](<https://www.redwoodresearch.org/blog/the-case-for-ensuring-that-powerful>) |
| 2024 | `adversarial-training` — `reward-hacking` | 2 | [1](<https://www.redwoodresearch.org/blog/catching-ais-red-handed>), [2](<https://www.redwoodresearch.org/blog/the-case-for-ensuring-that-powerful>) |
| 2024 | `alignment-faking` — `capability-elicitation` | 1 | [1](<https://openai.com/index/openai-o1-system-card/>) |
| 2024 | `alignment-faking` — `guardrails-filters` | 1 | [1](<https://openai.com/index/openai-o1-system-card/>) |
| 2024 | `alignment-faking` — `jailbreak-resistance` | 1 | [1](<https://openai.com/index/openai-o1-system-card/>) |
| 2024 | `alignment-faking` — `tool-computer-use` | 1 | [1](<https://openai.com/index/openai-o1-system-card/>) |
| 2024 | `capability-elicitation` — `jailbreak-resistance` | 1 | [1](<https://openai.com/index/openai-o1-system-card/>) |
| 2024 | `capability-elicitation` — `learning-from-feedback` | 2 | [1](<https://openai.com/index/openai-o1-system-card/>), [2](<https://www.redwoodresearch.org/blog/the-case-for-ensuring-that-powerful>) |
| 2024 | `capability-elicitation` — `probing` | 2 | [1](<https://openai.com/index/openai-o1-system-card/>), [2](<https://www.redwoodresearch.org/blog/the-case-for-ensuring-that-powerful>) |
| 2024 | `capability-elicitation` — `reward-hacking` | 2 | [1](<https://openai.com/index/openai-o1-system-card/>), [2](<https://www.redwoodresearch.org/blog/the-case-for-ensuring-that-powerful>) |
| 2024 | `capability-elicitation` — `scalable-oversight` | 1 | [1](<https://www.redwoodresearch.org/blog/the-case-for-ensuring-that-powerful>) |
| 2024 | `collusion` — `distribution-shift` | 1 | [1](<https://www.redwoodresearch.org/blog/measuring-whether-ais-can-statelessly>) |
| 2024 | `collusion` — `learning-from-feedback` | 2 | [1](<https://cdn.openai.com/papers/gpt-4-system-card.pdf>), [2](<https://www.redwoodresearch.org/blog/the-case-for-ensuring-that-powerful>) |
| 2024 | `collusion` — `probing` | 2 | [1](<https://cdn.openai.com/papers/gpt-4-system-card.pdf>), [2](<https://www.redwoodresearch.org/blog/the-case-for-ensuring-that-powerful>) |
| 2024 | `collusion` — `reward-hacking` | 1 | [1](<https://www.redwoodresearch.org/blog/the-case-for-ensuring-that-powerful>) |
| 2024 | `collusion` — `sandbagging` | 1 | [1](<https://www.redwoodresearch.org/blog/measuring-whether-ais-can-statelessly>) |
| 2024 | `collusion` — `scalable-oversight` | 1 | [1](<https://www.redwoodresearch.org/blog/the-case-for-ensuring-that-powerful>) |
| 2024 | `distribution-shift` — `sandbagging` | 1 | [1](<https://www.redwoodresearch.org/blog/measuring-whether-ais-can-statelessly>) |
| 2024 | `guardrails-filters` — `jailbreak-resistance` | 1 | [1](<https://openai.com/index/openai-o1-system-card/>) |
| 2024 | `guardrails-filters` — `learning-from-feedback` | 4 | [1](<https://assets.claude.com/c6a80a657af445f40e31afac050f3bf76d3b1404.pdf>), [2](<https://assets.claude.com/f2986af8d052f26236f6251da62d16172cfabd6e.pdf>), [3](<https://openai.com/index/openai-o1-system-card/>), [4](<https://www.anthropic.com/research/reward-tampering>) |
| 2024 | `guardrails-filters` — `probing` | 1 | [1](<https://openai.com/index/openai-o1-system-card/>) |
| 2024 | `guardrails-filters` — `reward-hacking` | 3 | [1](<https://openai.com/index/openai-o1-system-card/>), [2](<https://www.anthropic.com/research/reward-tampering>), [3](<https://www.redwoodresearch.org/blog/a-basic-systems-architecture-for>) |
| 2024 | `guardrails-filters` — `reward-specification` | 1 | [1](<https://www.anthropic.com/research/reward-tampering>) |
| 2024 | `human-uplift` — `learning-from-feedback` | 2 | [1](<https://assets.claude.com/c6a80a657af445f40e31afac050f3bf76d3b1404.pdf>), [2](<https://assets.claude.com/f2986af8d052f26236f6251da62d16172cfabd6e.pdf>) |
| 2024 | `insider-threat` — `learning-from-feedback` | 1 | [1](<https://www.redwoodresearch.org/blog/the-case-for-ensuring-that-powerful>) |
| 2024 | `insider-threat` — `probing` | 1 | [1](<https://www.redwoodresearch.org/blog/the-case-for-ensuring-that-powerful>) |
| 2024 | `insider-threat` — `reward-hacking` | 1 | [1](<https://www.redwoodresearch.org/blog/the-case-for-ensuring-that-powerful>) |
| 2024 | `insider-threat` — `scalable-oversight` | 1 | [1](<https://www.redwoodresearch.org/blog/the-case-for-ensuring-that-powerful>) |
| 2024 | `jailbreak-resistance` — `learning-from-feedback` | 1 | [1](<https://openai.com/index/openai-o1-system-card/>) |
| 2024 | `jailbreak-resistance` — `probing` | 1 | [1](<https://openai.com/index/openai-o1-system-card/>) |
| 2024 | `jailbreak-resistance` — `reward-hacking` | 1 | [1](<https://openai.com/index/openai-o1-system-card/>) |
| 2024 | `jailbreak-resistance` — `tool-computer-use` | 1 | [1](<https://openai.com/index/openai-o1-system-card/>) |
| 2024 | `learning-from-feedback` — `sandbagging` | 1 | [1](<https://alignment.anthropic.com/2024/safety-cases/index.html>) |
| 2024 | `learning-from-feedback` — `scalable-oversight` | 1 | [1](<https://www.redwoodresearch.org/blog/the-case-for-ensuring-that-powerful>) |
| 2024 | `learning-from-feedback` — `tool-computer-use` | 3 | [1](<https://assets.claude.com/c6a80a657af445f40e31afac050f3bf76d3b1404.pdf>), [2](<https://assets.claude.com/f2986af8d052f26236f6251da62d16172cfabd6e.pdf>), [3](<https://openai.com/index/openai-o1-system-card/>) |
| 2024 | `mechanistic-interpretability` — `sandbagging` | 1 | [1](<https://www.redwoodresearch.org/blog/catching-ais-red-handed>) |
| 2024 | `model-organisms` — `sandbagging` | 2 | [1](<https://alignment.anthropic.com/2024/safety-cases/index.html>), [2](<https://www.redwoodresearch.org/blog/catching-ais-red-handed>) |
| 2024 | `probing` — `sandbagging` | 1 | [1](<https://alignment.anthropic.com/2024/safety-cases/index.html>) |
| 2024 | `probing` — `scalable-oversight` | 1 | [1](<https://www.redwoodresearch.org/blog/the-case-for-ensuring-that-powerful>) |
| 2024 | `probing` — `tool-computer-use` | 1 | [1](<https://openai.com/index/openai-o1-system-card/>) |
| 2024 | `reward-hacking` — `sandbagging` | 1 | [1](<https://www.redwoodresearch.org/blog/catching-ais-red-handed>) |
| 2024 | `reward-hacking` — `scalable-oversight` | 1 | [1](<https://www.redwoodresearch.org/blog/the-case-for-ensuring-that-powerful>) |
| 2024 | `reward-hacking` — `tool-computer-use` | 1 | [1](<https://openai.com/index/openai-o1-system-card/>) |
| 2024 | `reward-specification` — `sandbagging` | 1 | [1](<https://alignment.anthropic.com/2024/safety-cases/index.html>) |
| 2024 | `sae-features` — `sandbagging` | 1 | [1](<https://alignment.anthropic.com/2024/safety-cases/index.html>) |
| 2025 | `adversarial-training` — `alignment-faking` | 2 | [1](<https://www.redwoodresearch.org/blog/how-will-we-update-about-scheming>), [2](<https://www.redwoodresearch.org/blog/when-does-training-a-model-change>) |
| 2025 | `adversarial-training` — `collusion` | 5 | [1](<https://www.redwoodresearch.org/blog/an-overview-of-areas-of-control-work>), [2](<https://www.redwoodresearch.org/blog/an-overview-of-control-measures>), [3](<https://www.redwoodresearch.org/blog/how-will-we-update-about-scheming>), [4](<https://www.redwoodresearch.org/blog/making-deals-with-early-schemers>), [5](<https://www.redwoodresearch.org/blog/misalignment-and-strategic-underperformance>) |
| 2025 | `adversarial-training` — `dangerous-capability-evals` | 1 | [1](<https://www.redwoodresearch.org/blog/misalignment-and-strategic-underperformance>) |
| 2025 | `adversarial-training` — `distribution-shift` | 2 | [1](<https://www.redwoodresearch.org/blog/an-overview-of-control-measures>), [2](<https://www.redwoodresearch.org/blog/two-proposed-projects-on-abstract>) |
| 2025 | `adversarial-training` — `guardrails-filters` | 1 | [1](<https://alignment.anthropic.com/2025/cheap-monitors/>) |
| 2025 | `adversarial-training` — `incident-reporting` | 2 | [1](<https://www.redwoodresearch.org/blog/an-overview-of-areas-of-control-work>), [2](<https://www.redwoodresearch.org/blog/an-overview-of-control-measures>) |
| 2025 | `adversarial-training` — `insider-threat` | 2 | [1](<https://www.redwoodresearch.org/blog/an-overview-of-areas-of-control-work>), [2](<https://www.redwoodresearch.org/blog/an-overview-of-control-measures>) |
| 2025 | `adversarial-training` — `mechanistic-interpretability` | 3 | [1](<https://alignment.anthropic.com/2025/cheap-monitors/>), [2](<https://www.redwoodresearch.org/blog/an-overview-of-control-measures>), [3](<https://www.redwoodresearch.org/blog/how-will-we-update-about-scheming>) |
| 2025 | `adversarial-training` — `model-organisms` | 5 | [1](<https://www.redwoodresearch.org/blog/an-overview-of-areas-of-control-work>), [2](<https://www.redwoodresearch.org/blog/how-will-we-update-about-scheming>), [3](<https://www.redwoodresearch.org/blog/making-deals-with-early-schemers>), [4](<https://www.redwoodresearch.org/blog/two-proposed-projects-on-abstract>), [5](<https://www.redwoodresearch.org/blog/when-does-training-a-model-change>) |
| 2025 | `adversarial-training` — `probing` | 2 | [1](<https://alignment.anthropic.com/2025/cheap-monitors/>), [2](<https://www.redwoodresearch.org/blog/an-overview-of-areas-of-control-work>) |
| 2025 | `adversarial-training` — `reward-hacking` | 4 | [1](<https://www.redwoodresearch.org/blog/an-overview-of-areas-of-control-work>), [2](<https://www.redwoodresearch.org/blog/how-will-we-update-about-scheming>), [3](<https://www.redwoodresearch.org/blog/two-proposed-projects-on-abstract>), [4](<https://www.redwoodresearch.org/blog/when-does-training-a-model-change>) |
| 2025 | `adversarial-training` — `sae-features` | 1 | [1](<https://alignment.anthropic.com/2025/cheap-monitors/>) |
| 2025 | `adversarial-training` — `sandboxing-permissions` | 2 | [1](<https://www.redwoodresearch.org/blog/an-overview-of-areas-of-control-work>), [2](<https://www.redwoodresearch.org/blog/an-overview-of-control-measures>) |
| 2025 | `agent-foundations` — `scalable-oversight` | 1 | [1](<https://www.redwoodresearch.org/blog/the-case-for-countermeasures-to-memetic>) |
| 2025 | `alignment-faking` — `benchmark-design` | 1 | [1](<https://www.redwoodresearch.org/blog/sonnet-45s-eval-gaming-seriously>) |
| 2025 | `alignment-faking` — `capability-elicitation` | 3 | [1](<https://alignment.anthropic.com/2025/automated-auditing/>), [2](<https://www.redwoodresearch.org/blog/guide>), [3](<https://www.redwoodresearch.org/blog/handling-schemers-if-shutdown-is>) |
| 2025 | `alignment-faking` — `collusion` | 6 | [1](<https://alignment.anthropic.com/2025/alignment-faking-mitigations/>), [2](<https://metr.org/blog/2025-08-08-cot-may-be-highly-informative-despite-unfaithfulness/>), [3](<https://www.redwoodresearch.org/blog/guide>), [4](<https://www.redwoodresearch.org/blog/handling-schemers-if-shutdown-is>), [5](<https://www.redwoodresearch.org/blog/how-will-we-update-about-scheming>), [6](<https://www.redwoodresearch.org/blog/recent-redwood-research-project-proposals>) |
| 2025 | `alignment-faking` — `cot-faithfulness` | 1 | [1](<https://metr.org/blog/2025-08-08-cot-may-be-highly-informative-despite-unfaithfulness/>) |
| 2025 | `alignment-faking` — `multi-agent-dynamics` | 2 | [1](<https://alignment.anthropic.com/2025/recommended-directions/index.html>), [2](<https://www.redwoodresearch.org/blog/how-might-we-safely-pass-the-buck>) |
| 2025 | `alignment-faking` — `sandbagging` | 10 | [1](<https://alignment.anthropic.com/2025/automated-auditing/>), [2](<https://alignment.anthropic.com/2025/automated-researchers-sandbag/>), [3](<https://alignment.anthropic.com/2025/bumpers/>), [4](<https://metr.org/blog/2025-08-08-cot-may-be-highly-informative-despite-unfaithfulness/>), [5](<https://www.redwoodresearch.org/blog/being-honest-with-ais>), [6](<https://www.redwoodresearch.org/blog/extending-control-evaluations-to>), [7](<https://www.redwoodresearch.org/blog/guide>), [8](<https://www.redwoodresearch.org/blog/handling-schemers-if-shutdown-is>), [9](<https://www.redwoodresearch.org/blog/how-will-we-update-about-scheming>), [10](<https://www.redwoodresearch.org/blog/when-does-training-a-model-change>) |
| 2025 | `alignment-faking` — `scalable-oversight` | 2 | [1](<https://alignment.anthropic.com/2025/recommended-directions/index.html>), [2](<https://www.redwoodresearch.org/blog/the-case-for-countermeasures-to-memetic>) |
| 2025 | `alignment-faking` — `scheming-deception-evals` | 1 | [1](<https://alignment.anthropic.com/2025/automated-auditing/>) |
| 2025 | `alignment-faking` — `tool-computer-use` | 1 | [1](<https://alignment.anthropic.com/2025/openai-findings/>) |
| 2025 | `alignment-faking` — `unlearning` | 1 | [1](<https://alignment.anthropic.com/2025/recommended-directions/index.html>) |
| 2025 | `benchmark-design` — `distribution-shift` | 1 | [1](<https://www.redwoodresearch.org/blog/sonnet-45s-eval-gaming-seriously>) |
| 2025 | `benchmark-design` — `mechanistic-interpretability` | 1 | [1](<https://www.redwoodresearch.org/blog/sonnet-45s-eval-gaming-seriously>) |
| 2025 | `benchmark-design` — `model-organisms` | 2 | [1](<https://metr.org/blog/2025-10-14-malt-dataset-of-natural-and-prompted-behaviors/>), [2](<https://www.redwoodresearch.org/blog/the-behavioral-selection-model-for>) |
| 2025 | `benchmark-design` — `reward-hacking` | 2 | [1](<https://metr.org/blog/2025-10-14-malt-dataset-of-natural-and-prompted-behaviors/>), [2](<https://www.redwoodresearch.org/blog/the-behavioral-selection-model-for>) |
| 2025 | `benchmark-design` — `reward-specification` | 1 | [1](<https://www.redwoodresearch.org/blog/the-behavioral-selection-model-for>) |
| 2025 | `benchmark-design` — `sae-features` | 1 | [1](<https://www.redwoodresearch.org/blog/sonnet-45s-eval-gaming-seriously>) |
| 2025 | `capability-elicitation` — `distribution-shift` | 2 | [1](<https://alignment.anthropic.com/2025/automated-auditing/>), [2](<https://www.redwoodresearch.org/blog/when-does-capability-elicitation>) |
| 2025 | `capability-elicitation` — `learning-from-feedback` | 1 | [1](<https://www.redwoodresearch.org/blog/when-does-capability-elicitation>) |
| 2025 | `capability-elicitation` — `model-organisms` | 1 | [1](<https://www.redwoodresearch.org/blog/handling-schemers-if-shutdown-is>) |
| 2025 | `capability-elicitation` — `probing` | 1 | [1](<https://alignment.anthropic.com/2025/automated-auditing/>) |
| 2025 | `capability-elicitation` — `reward-hacking` | 2 | [1](<https://alignment.anthropic.com/2025/automated-auditing/>), [2](<https://www.redwoodresearch.org/blog/whats-going-on-with-ai-progress-and>) |
| 2025 | `capability-elicitation` — `sae-features` | 1 | [1](<https://alignment.anthropic.com/2025/automated-auditing/>) |
| 2025 | `capability-elicitation` — `sandbagging` | 4 | [1](<https://alignment.anthropic.com/2025/automated-auditing/>), [2](<https://www.redwoodresearch.org/blog/guide>), [3](<https://www.redwoodresearch.org/blog/handling-schemers-if-shutdown-is>), [4](<https://www.redwoodresearch.org/blog/when-does-capability-elicitation>) |
| 2025 | `capability-elicitation` — `scheming-deception-evals` | 1 | [1](<https://alignment.anthropic.com/2025/automated-auditing/>) |
| 2025 | `collusion` — `cot-faithfulness` | 1 | [1](<https://metr.org/blog/2025-08-08-cot-may-be-highly-informative-despite-unfaithfulness/>) |
| 2025 | `collusion` — `distribution-shift` | 3 | [1](<https://metr.org/blog/2025-08-08-cot-may-be-highly-informative-despite-unfaithfulness/>), [2](<https://www.redwoodresearch.org/blog/an-overview-of-control-measures>), [3](<https://www.redwoodresearch.org/blog/when-does-capability-elicitation>) |
| 2025 | `collusion` — `international-coordination` | 1 | [1](<https://www.redwoodresearch.org/blog/prospects-for-studying-actual-schemers>) |
| 2025 | `collusion` — `learning-from-feedback` | 3 | [1](<https://alignment.anthropic.com/2025/alignment-faking-mitigations/>), [2](<https://metr.org/blog/2025-08-08-cot-may-be-highly-informative-despite-unfaithfulness/>), [3](<https://www.redwoodresearch.org/blog/when-does-capability-elicitation>) |
| 2025 | `collusion` — `mechanistic-interpretability` | 3 | [1](<https://alignment.anthropic.com/2025/alignment-faking-mitigations/>), [2](<https://www.redwoodresearch.org/blog/an-overview-of-control-measures>), [3](<https://www.redwoodresearch.org/blog/how-will-we-update-about-scheming>) |
| 2025 | `collusion` — `model-organisms` | 10 | [1](<https://alignment.anthropic.com/2025/alignment-faking-mitigations/>), [2](<https://metr.org/blog/2025-08-08-cot-may-be-highly-informative-despite-unfaithfulness/>), [3](<https://www.redwoodresearch.org/blog/7-tractable-directions-in-ai-control>), [4](<https://www.redwoodresearch.org/blog/an-overview-of-areas-of-control-work>), [5](<https://www.redwoodresearch.org/blog/handling-schemers-if-shutdown-is>), [6](<https://www.redwoodresearch.org/blog/how-will-we-update-about-scheming>), [7](<https://www.redwoodresearch.org/blog/making-deals-with-early-schemers>), [8](<https://www.redwoodresearch.org/blog/notes-on-handling-non-concentrated>), [9](<https://www.redwoodresearch.org/blog/prospects-for-studying-actual-schemers>), [10](<https://www.redwoodresearch.org/blog/what-training-data-should-developers>) |
| 2025 | `collusion` — `probing` | 4 | [1](<https://www.redwoodresearch.org/blog/7-tractable-directions-in-ai-control>), [2](<https://www.redwoodresearch.org/blog/an-overview-of-areas-of-control-work>), [3](<https://www.redwoodresearch.org/blog/prefix-cache-untrusted-monitors-a>), [4](<https://www.redwoodresearch.org/blog/prospects-for-studying-actual-schemers>) |
| 2025 | `collusion` — `reward-hacking` | 6 | [1](<https://alignment.anthropic.com/2025/alignment-faking-mitigations/>), [2](<https://metr.org/blog/2025-08-08-cot-may-be-highly-informative-despite-unfaithfulness/>), [3](<https://www.redwoodresearch.org/blog/an-overview-of-areas-of-control-work>), [4](<https://www.redwoodresearch.org/blog/how-will-we-update-about-scheming>), [5](<https://www.redwoodresearch.org/blog/prospects-for-studying-actual-schemers>), [6](<https://www.redwoodresearch.org/blog/recent-redwood-research-project-proposals>) |
| 2025 | `collusion` — `sandbagging` | 16 | [1](<https://metr.org/blog/2025-08-08-cot-may-be-highly-informative-despite-unfaithfulness/>), [2](<https://www.redwoodresearch.org/blog/7-tractable-directions-in-ai-control>), [3](<https://www.redwoodresearch.org/blog/an-overview-of-areas-of-control-work>), [4](<https://www.redwoodresearch.org/blog/an-overview-of-control-measures>), [5](<https://www.redwoodresearch.org/blog/four-places-where-you-can-put-llm>), [6](<https://www.redwoodresearch.org/blog/guide>), [7](<https://www.redwoodresearch.org/blog/handling-schemers-if-shutdown-is>), [8](<https://www.redwoodresearch.org/blog/how-will-we-update-about-scheming>), [9](<https://www.redwoodresearch.org/blog/making-deals-with-early-schemers>), [10](<https://www.redwoodresearch.org/blog/misalignment-and-strategic-underperformance>), [11](<https://www.redwoodresearch.org/blog/notes-on-handling-non-concentrated>), [12](<https://www.redwoodresearch.org/blog/prefix-cache-untrusted-monitors-a>), [13](<https://www.redwoodresearch.org/blog/thoughts-on-the-conservative-assumptions>), [14](<https://www.redwoodresearch.org/blog/what-training-data-should-developers>), [15](<https://www.redwoodresearch.org/blog/whats-worse-spies-or-schemers>), [16](<https://www.redwoodresearch.org/blog/when-does-capability-elicitation>) |
| 2025 | `collusion` — `scalable-oversight` | 2 | [1](<https://www.redwoodresearch.org/blog/misalignment-and-strategic-underperformance>), [2](<https://www.redwoodresearch.org/blog/what-training-data-should-developers>) |
| 2025 | `collusion` — `scheming-deception-evals` | 1 | [1](<https://www.redwoodresearch.org/blog/misalignment-and-strategic-underperformance>) |
| 2025 | `compute-governance` — `sandbagging` | 1 | [1](<https://www.redwoodresearch.org/blog/focus-transparency-on-risk-reports>) |
| 2025 | `cot-faithfulness` — `distribution-shift` | 1 | [1](<https://metr.org/blog/2025-08-08-cot-may-be-highly-informative-despite-unfaithfulness/>) |
| 2025 | `cot-faithfulness` — `learning-from-feedback` | 1 | [1](<https://metr.org/blog/2025-08-08-cot-may-be-highly-informative-despite-unfaithfulness/>) |
| 2025 | `cot-faithfulness` — `model-organisms` | 1 | [1](<https://metr.org/blog/2025-08-08-cot-may-be-highly-informative-despite-unfaithfulness/>) |
| 2025 | `cot-faithfulness` — `reward-hacking` | 2 | [1](<https://metr.org/blog/2025-08-08-cot-may-be-highly-informative-despite-unfaithfulness/>), [2](<https://www.anthropic.com/research/reasoning-models-dont-say-think>) |
| 2025 | `dangerous-capability-evals` — `sandbagging` | 1 | [1](<https://www.redwoodresearch.org/blog/misalignment-and-strategic-underperformance>) |
| 2025 | `dangerous-capability-evals` — `scalable-oversight` | 1 | [1](<https://www.redwoodresearch.org/blog/misalignment-and-strategic-underperformance>) |
| 2025 | `dangerous-capability-evals` — `scheming-deception-evals` | 1 | [1](<https://www.redwoodresearch.org/blog/misalignment-and-strategic-underperformance>) |
| 2025 | `distribution-shift` — `incident-reporting` | 1 | [1](<https://www.redwoodresearch.org/blog/an-overview-of-control-measures>) |
| 2025 | `distribution-shift` — `insider-threat` | 1 | [1](<https://www.redwoodresearch.org/blog/an-overview-of-control-measures>) |
| 2025 | `distribution-shift` — `multi-agent-dynamics` | 2 | [1](<https://alignment.anthropic.com/2025/recommended-directions/index.html>), [2](<https://www.redwoodresearch.org/blog/how-might-we-safely-pass-the-buck>) |
| 2025 | `distribution-shift` — `prompt-injection` | 1 | [1](<https://alignment.anthropic.com/2025/honesty-elicitation/>) |
| 2025 | `distribution-shift` — `sandbagging` | 6 | [1](<https://alignment.anthropic.com/2025/automated-auditing/>), [2](<https://metr.org/blog/2025-08-08-cot-may-be-highly-informative-despite-unfaithfulness/>), [3](<https://www.redwoodresearch.org/blog/an-overview-of-control-measures>), [4](<https://www.redwoodresearch.org/blog/extending-control-evaluations-to>), [5](<https://www.redwoodresearch.org/blog/two-proposed-projects-on-abstract>), [6](<https://www.redwoodresearch.org/blog/when-does-capability-elicitation>) |
| 2025 | `distribution-shift` — `sandboxing-permissions` | 1 | [1](<https://www.redwoodresearch.org/blog/an-overview-of-control-measures>) |
| 2025 | `distribution-shift` — `scalable-oversight` | 1 | [1](<https://alignment.anthropic.com/2025/recommended-directions/index.html>) |
| 2025 | `distribution-shift` — `scheming-deception-evals` | 1 | [1](<https://alignment.anthropic.com/2025/automated-auditing/>) |
| 2025 | `distribution-shift` — `unlearning` | 1 | [1](<https://alignment.anthropic.com/2025/recommended-directions/index.html>) |
| 2025 | `guardrails-filters` — `jailbreak-resistance` | 1 | [1](<https://www.anthropic.com/research/constitutional-classifiers>) |
| 2025 | `guardrails-filters` — `mechanistic-interpretability` | 1 | [1](<https://alignment.anthropic.com/2025/cheap-monitors/>) |
| 2025 | `guardrails-filters` — `probing` | 1 | [1](<https://alignment.anthropic.com/2025/cheap-monitors/>) |
| 2025 | `guardrails-filters` — `sae-features` | 1 | [1](<https://alignment.anthropic.com/2025/cheap-monitors/>) |
| 2025 | `incident-reporting` — `mechanistic-interpretability` | 1 | [1](<https://www.redwoodresearch.org/blog/an-overview-of-control-measures>) |
| 2025 | `incident-reporting` — `model-organisms` | 1 | [1](<https://www.redwoodresearch.org/blog/an-overview-of-areas-of-control-work>) |
| 2025 | `incident-reporting` — `probing` | 1 | [1](<https://www.redwoodresearch.org/blog/an-overview-of-areas-of-control-work>) |
| 2025 | `incident-reporting` — `reward-hacking` | 1 | [1](<https://www.redwoodresearch.org/blog/an-overview-of-areas-of-control-work>) |
| 2025 | `incident-reporting` — `sandbagging` | 2 | [1](<https://www.redwoodresearch.org/blog/an-overview-of-areas-of-control-work>), [2](<https://www.redwoodresearch.org/blog/an-overview-of-control-measures>) |
| 2025 | `insider-threat` — `mechanistic-interpretability` | 2 | [1](<https://www.redwoodresearch.org/blog/an-overview-of-control-measures>), [2](<https://www.redwoodresearch.org/blog/the-thinking-machines-tinker-api>) |
| 2025 | `insider-threat` — `model-organisms` | 1 | [1](<https://www.redwoodresearch.org/blog/an-overview-of-areas-of-control-work>) |
| 2025 | `insider-threat` — `probing` | 1 | [1](<https://www.redwoodresearch.org/blog/an-overview-of-areas-of-control-work>) |
| 2025 | `insider-threat` — `reward-hacking` | 1 | [1](<https://www.redwoodresearch.org/blog/an-overview-of-areas-of-control-work>) |
| 2025 | `insider-threat` — `sandbagging` | 2 | [1](<https://www.redwoodresearch.org/blog/an-overview-of-areas-of-control-work>), [2](<https://www.redwoodresearch.org/blog/an-overview-of-control-measures>) |
| 2025 | `international-coordination` — `model-organisms` | 1 | [1](<https://www.redwoodresearch.org/blog/prospects-for-studying-actual-schemers>) |
| 2025 | `international-coordination` — `probing` | 1 | [1](<https://www.redwoodresearch.org/blog/prospects-for-studying-actual-schemers>) |
| 2025 | `international-coordination` — `reward-hacking` | 1 | [1](<https://www.redwoodresearch.org/blog/prospects-for-studying-actual-schemers>) |
| 2025 | `learning-from-feedback` — `prompt-injection` | 1 | [1](<https://alignment.anthropic.com/2025/honesty-elicitation/>) |
| 2025 | `learning-from-feedback` — `sandbagging` | 3 | [1](<https://metr.org/blog/2025-02-27-gpt-4-5-evals/>), [2](<https://metr.org/blog/2025-08-08-cot-may-be-highly-informative-despite-unfaithfulness/>), [3](<https://www.redwoodresearch.org/blog/when-does-capability-elicitation>) |
| 2025 | `mechanistic-interpretability` — `multi-agent-dynamics` | 1 | [1](<https://alignment.anthropic.com/2025/recommended-directions/index.html>) |
| 2025 | `mechanistic-interpretability` — `sandbagging` | 3 | [1](<https://alignment.anthropic.com/2025/bumpers/>), [2](<https://www.redwoodresearch.org/blog/an-overview-of-control-measures>), [3](<https://www.redwoodresearch.org/blog/how-will-we-update-about-scheming>) |
| 2025 | `mechanistic-interpretability` — `sandboxing-permissions` | 1 | [1](<https://www.redwoodresearch.org/blog/an-overview-of-control-measures>) |
| 2025 | `mechanistic-interpretability` — `scalable-oversight` | 1 | [1](<https://alignment.anthropic.com/2025/recommended-directions/index.html>) |
| 2025 | `mechanistic-interpretability` — `unlearning` | 1 | [1](<https://alignment.anthropic.com/2025/recommended-directions/index.html>) |
| 2025 | `model-organisms` — `prompt-injection` | 1 | [1](<https://alignment.anthropic.com/2025/honesty-elicitation/>) |
| 2025 | `model-organisms` — `sandbagging` | 16 | [1](<https://alignment.anthropic.com/2025/bumpers/>), [2](<https://metr.org/blog/2025-08-08-cot-may-be-highly-informative-despite-unfaithfulness/>), [3](<https://metr.org/blog/2025-10-14-malt-dataset-of-natural-and-prompted-behaviors/>), [4](<https://www.redwoodresearch.org/blog/7-tractable-directions-in-ai-control>), [5](<https://www.redwoodresearch.org/blog/ais-at-the-current-capability-level>), [6](<https://www.redwoodresearch.org/blog/an-overview-of-areas-of-control-work>), [7](<https://www.redwoodresearch.org/blog/being-honest-with-ais>), [8](<https://www.redwoodresearch.org/blog/handling-schemers-if-shutdown-is>), [9](<https://www.redwoodresearch.org/blog/how-will-we-update-about-scheming>), [10](<https://www.redwoodresearch.org/blog/making-deals-with-early-schemers>), [11](<https://www.redwoodresearch.org/blog/notes-on-cooperating-with-unaligned>), [12](<https://www.redwoodresearch.org/blog/notes-on-handling-non-concentrated>), [13](<https://www.redwoodresearch.org/blog/the-behavioral-selection-model-for>), [14](<https://www.redwoodresearch.org/blog/two-proposed-projects-on-abstract>), [15](<https://www.redwoodresearch.org/blog/what-training-data-should-developers>), [16](<https://www.redwoodresearch.org/blog/when-does-training-a-model-change>) |
| 2025 | `model-organisms` — `sandboxing-permissions` | 1 | [1](<https://www.redwoodresearch.org/blog/an-overview-of-areas-of-control-work>) |
| 2025 | `model-organisms` — `scalable-oversight` | 2 | [1](<https://www.redwoodresearch.org/blog/the-case-for-countermeasures-to-memetic>), [2](<https://www.redwoodresearch.org/blog/what-training-data-should-developers>) |
| 2025 | `model-weight-security` — `scalable-oversight` | 1 | [1](<https://www.redwoodresearch.org/blog/planning-for-extreme-ai-risks>) |
| 2025 | `multi-agent-dynamics` — `reward-hacking` | 1 | [1](<https://www.redwoodresearch.org/blog/how-might-we-safely-pass-the-buck>) |
| 2025 | `probing` — `prompt-injection` | 1 | [1](<https://alignment.anthropic.com/2025/honesty-elicitation/>) |
| 2025 | `probing` — `sandbagging` | 5 | [1](<https://alignment.anthropic.com/2025/automated-auditing/>), [2](<https://alignment.anthropic.com/2025/wont-vs-cant/>), [3](<https://www.redwoodresearch.org/blog/7-tractable-directions-in-ai-control>), [4](<https://www.redwoodresearch.org/blog/an-overview-of-areas-of-control-work>), [5](<https://www.redwoodresearch.org/blog/prefix-cache-untrusted-monitors-a>) |
| 2025 | `probing` — `sandboxing-permissions` | 1 | [1](<https://www.redwoodresearch.org/blog/an-overview-of-areas-of-control-work>) |
| 2025 | `probing` — `scheming-deception-evals` | 1 | [1](<https://alignment.anthropic.com/2025/automated-auditing/>) |
| 2025 | `prompt-injection` — `representation-engineering` | 1 | [1](<https://alignment.anthropic.com/2025/honesty-elicitation/>) |
| 2025 | `prompt-injection` — `reward-hacking` | 1 | [1](<https://alignment.anthropic.com/2025/honesty-elicitation/>) |
| 2025 | `prompt-injection` — `sae-features` | 1 | [1](<https://alignment.anthropic.com/2025/honesty-elicitation/>) |
| 2025 | `reward-hacking` — `sandbagging` | 11 | [1](<https://alignment.anthropic.com/2025/automated-auditing/>), [2](<https://alignment.anthropic.com/2025/bumpers/>), [3](<https://metr.org/blog/2025-02-27-gpt-4-5-evals/>), [4](<https://metr.org/blog/2025-08-08-cot-may-be-highly-informative-despite-unfaithfulness/>), [5](<https://metr.org/blog/2025-10-14-malt-dataset-of-natural-and-prompted-behaviors/>), [6](<https://www.redwoodresearch.org/blog/an-overview-of-areas-of-control-work>), [7](<https://www.redwoodresearch.org/blog/how-training-gamers-might-function>), [8](<https://www.redwoodresearch.org/blog/how-will-we-update-about-scheming>), [9](<https://www.redwoodresearch.org/blog/the-behavioral-selection-model-for>), [10](<https://www.redwoodresearch.org/blog/two-proposed-projects-on-abstract>), [11](<https://www.redwoodresearch.org/blog/when-does-training-a-model-change>) |
| 2025 | `reward-hacking` — `sandboxing-permissions` | 2 | [1](<https://www.redwoodresearch.org/blog/an-overview-of-areas-of-control-work>), [2](<https://www.redwoodresearch.org/blog/basharena-and-control-setting-design>) |
| 2025 | `reward-hacking` — `scheming-deception-evals` | 1 | [1](<https://alignment.anthropic.com/2025/automated-auditing/>) |
| 2025 | `reward-specification` — `sandbagging` | 1 | [1](<https://www.redwoodresearch.org/blog/the-behavioral-selection-model-for>) |
| 2025 | `sae-features` — `sandbagging` | 1 | [1](<https://alignment.anthropic.com/2025/automated-auditing/>) |
| 2025 | `sae-features` — `scheming-deception-evals` | 1 | [1](<https://alignment.anthropic.com/2025/automated-auditing/>) |
| 2025 | `sandbagging` — `sandboxing-permissions` | 2 | [1](<https://www.redwoodresearch.org/blog/an-overview-of-areas-of-control-work>), [2](<https://www.redwoodresearch.org/blog/an-overview-of-control-measures>) |
| 2025 | `scalable-oversight` — `supply-chain` | 1 | [1](<https://www.redwoodresearch.org/blog/planning-for-extreme-ai-risks>) |
| 2026 | `adversarial-training` — `collusion` | 1 | [1](<https://www.redwoodresearch.org/blog/sota-alignment-assessments-dont-strongly>) |
| 2026 | `adversarial-training` — `cot-monitorability` | 1 | [1](<https://www.redwoodresearch.org/blog/sota-alignment-assessments-dont-strongly>) |
| 2026 | `adversarial-training` — `distribution-shift` | 1 | [1](<https://www.redwoodresearch.org/blog/sota-alignment-assessments-dont-strongly>) |
| 2026 | `adversarial-training` — `mechanistic-interpretability` | 1 | [1](<https://www.redwoodresearch.org/blog/the-inaugural-redwood-research-podcast>) |
| 2026 | `adversarial-training` — `model-organisms` | 2 | [1](<https://www.redwoodresearch.org/blog/paper-distillation-for-incrimination>), [2](<https://www.redwoodresearch.org/blog/sota-alignment-assessments-dont-strongly>) |
| 2026 | `adversarial-training` — `model-safeguards-bio` | 1 | [1](<https://deploymentsafety.openai.com/gpt-6-2-chatgpt>) |
| 2026 | `adversarial-training` — `prompt-injection` | 1 | [1](<https://deploymentsafety.openai.com/gpt-6-2-chatgpt>) |
| 2026 | `agent-foundations` — `jailbreak-resistance` | 1 | [1](<https://www.redwoodresearch.org/blog/how-should-we-define-capabilities>) |
| 2026 | `agent-foundations` — `sandbagging` | 1 | [1](<https://www.redwoodresearch.org/blog/how-should-we-define-capabilities>) |
| 2026 | `agent-foundations` — `scalable-oversight` | 1 | [1](<https://www.redwoodresearch.org/blog/how-should-we-define-capabilities>) |
| 2026 | `agent-oversight` — `alignment-faking` | 1 | [1](<https://www.redwoodresearch.org/blog/gemini-4-safety-reports-dont-demonstrate>) |
| 2026 | `agent-oversight` — `benchmark-design` | 1 | [1](<https://www.redwoodresearch.org/blog/gemini-4-safety-reports-dont-demonstrate>) |
| 2026 | `agent-oversight` — `cot-faithfulness` | 2 | [1](<https://www.redwoodresearch.org/blog/gemini-4-safety-reports-dont-demonstrate>), [2](<https://www.redwoodresearch.org/blog/we-dont-understand-whether-gdm-intentionally>) |
| 2026 | `agent-oversight` — `distribution-shift` | 1 | [1](<https://www.redwoodresearch.org/blog/the-case-for-satiating-cheaply-satisfied>) |
| 2026 | `agent-oversight` — `learning-from-feedback` | 1 | [1](<https://metr.org/blog/2026-05-19-frontier-risk-report/>) |
| 2026 | `agent-oversight` — `model-organisms` | 1 | [1](<https://metr.org/blog/2026-05-19-frontier-risk-report/>) |
| 2026 | `agent-oversight` — `probing` | 1 | [1](<https://metr.org/blog/2026-05-19-frontier-risk-report/>) |
| 2026 | `agent-oversight` — `reward-hacking` | 3 | [1](<https://metr.org/blog/2026-05-19-frontier-risk-report/>), [2](<https://openai.com/safety-alignment/how-we-detect-frontier-model-misalignment/>), [3](<https://www.redwoodresearch.org/blog/gemini-4-safety-reports-dont-demonstrate>) |
| 2026 | `agent-oversight` — `sandbagging` | 3 | [1](<https://openai.com/safety-alignment/how-we-detect-frontier-model-misalignment/>), [2](<https://www.redwoodresearch.org/blog/gemini-4-safety-reports-dont-demonstrate>), [3](<https://www.redwoodresearch.org/blog/the-case-for-satiating-cheaply-satisfied>) |
| 2026 | `alignment-faking` — `benchmark-design` | 9 | [1](<https://alignment.anthropic.com/2026/pretraining-misalignment/>), [2](<https://alignment.anthropic.com/2026/psm/>), [3](<https://alignment.anthropic.com/2026/reward-seeker/>), [4](<https://anthropic.com/claude-opus-4-6-system-card>), [5](<https://www.redwoodresearch.org/blog/a-taxonomy-of-barriers-to-trading>), [6](<https://www.redwoodresearch.org/blog/ai-futurism-reading-list>), [7](<https://www.redwoodresearch.org/blog/gemini-4-safety-reports-dont-demonstrate>), [8](<https://www.redwoodresearch.org/blog/latent-reasoning-architectures-would>), [9](<https://www.redwoodresearch.org/blog/towards-understanding-score-seeking>) |
| 2026 | `alignment-faking` — `collusion` | 6 | [1](<https://alignment.anthropic.com/2026/psm/>), [2](<https://alignment.anthropic.com/2026/reward-seeker/>), [3](<https://www.redwoodresearch.org/blog/a-taxonomy-of-barriers-to-trading>), [4](<https://www.redwoodresearch.org/blog/ai-futurism-reading-list>), [5](<https://www.redwoodresearch.org/blog/gemini-4-safety-reports-dont-demonstrate>), [6](<https://www.redwoodresearch.org/blog/latent-reasoning-architectures-would>) |
| 2026 | `alignment-faking` — `cot-faithfulness` | 1 | [1](<https://www.redwoodresearch.org/blog/gemini-4-safety-reports-dont-demonstrate>) |
| 2026 | `alignment-faking` — `cot-monitorability` | 3 | [1](<https://openai.com/safety-alignment/update-aware-reasoning/>), [2](<https://www.redwoodresearch.org/blog/gemini-4-safety-reports-dont-demonstrate>), [3](<https://www.redwoodresearch.org/blog/latent-reasoning-architectures-would>) |
| 2026 | `alignment-faking` — `eval-infrastructure` | 1 | [1](<https://anthropic.com/claude-opus-4-6-system-card>) |
| 2026 | `alignment-faking` — `guardrails-filters` | 1 | [1](<https://alignment.anthropic.com/2026/reward-seeker/>) |
| 2026 | `alignment-faking` — `incident-reporting` | 1 | [1](<https://www.redwoodresearch.org/blog/the-openaihuggingface-incident-redwood>) |
| 2026 | `alignment-faking` — `jailbreak-resistance` | 1 | [1](<https://www.redwoodresearch.org/blog/how-should-we-define-capabilities>) |
| 2026 | `alignment-faking` — `multi-agent-dynamics` | 1 | [1](<https://anthropic.com/claude-opus-4-6-system-card>) |
| 2026 | `alignment-faking` — `offensive-cyber-evals` | 1 | [1](<https://alignment.anthropic.com/2026/reward-seeker/>) |
| 2026 | `alignment-faking` — `prompt-injection` | 2 | [1](<https://alignment.anthropic.com/2026/pretraining-misalignment/>), [2](<https://anthropic.com/claude-opus-4-6-system-card>) |
| 2026 | `alignment-faking` — `sandbagging` | 7 | [1](<https://alignment.anthropic.com/2026/reward-seeker/>), [2](<https://anthropic.com/claude-opus-4-6-system-card>), [3](<https://www.redwoodresearch.org/blog/a-taxonomy-of-barriers-to-trading>), [4](<https://www.redwoodresearch.org/blog/ai-futurism-reading-list>), [5](<https://www.redwoodresearch.org/blog/gemini-4-safety-reports-dont-demonstrate>), [6](<https://www.redwoodresearch.org/blog/how-should-we-define-capabilities>), [7](<https://www.redwoodresearch.org/blog/latent-reasoning-architectures-would>) |
| 2026 | `alignment-faking` — `sandboxing-permissions` | 1 | [1](<https://www.redwoodresearch.org/blog/gemini-4-safety-reports-dont-demonstrate>) |
| 2026 | `alignment-faking` — `scalable-oversight` | 3 | [1](<https://www.redwoodresearch.org/blog/a-taxonomy-of-barriers-to-trading>), [2](<https://www.redwoodresearch.org/blog/how-do-we-more-safely-defer-to-ais>), [3](<https://www.redwoodresearch.org/blog/how-should-we-define-capabilities>) |
| 2026 | `alignment-faking` — `scheming-deception-evals` | 1 | [1](<https://alignment.anthropic.com/2026/automated-em-search/>) |
| 2026 | `alignment-faking` — `tool-computer-use` | 2 | [1](<https://alignment.anthropic.com/2026/pretraining-misalignment/>), [2](<https://anthropic.com/claude-opus-4-6-system-card>) |
| 2026 | `benchmark-design` — `collusion` | 8 | [1](<https://alignment.anthropic.com/2026/psm/>), [2](<https://alignment.anthropic.com/2026/reward-seeker/>), [3](<https://www.redwoodresearch.org/blog/a-taxonomy-of-barriers-to-trading>), [4](<https://www.redwoodresearch.org/blog/ai-futurism-reading-list>), [5](<https://www.redwoodresearch.org/blog/gemini-4-safety-reports-dont-demonstrate>), [6](<https://www.redwoodresearch.org/blog/latent-reasoning-architectures-would>), [7](<https://www.redwoodresearch.org/blog/risk-from-fitness-seeking-ais-mechanisms>), [8](<https://www.redwoodresearch.org/blog/sota-alignment-assessments-dont-strongly>) |
| 2026 | `benchmark-design` — `cot-monitorability` | 5 | [1](<https://www.redwoodresearch.org/blog/astra-covertly-underperforming-on>), [2](<https://www.redwoodresearch.org/blog/gemini-4-safety-reports-dont-demonstrate>), [3](<https://www.redwoodresearch.org/blog/latent-reasoning-architectures-would>), [4](<https://www.redwoodresearch.org/blog/preventing-ai-research-sabotage-will-be>), [5](<https://www.redwoodresearch.org/blog/sota-alignment-assessments-dont-strongly>) |
| 2026 | `benchmark-design` — `distribution-shift` | 4 | [1](<https://openai.com/index/managing-frontier-ai-risk/>), [2](<https://openai.com/safety-alignment/eval-production-behavior-gap/>), [3](<https://www.redwoodresearch.org/blog/a-taxonomy-of-barriers-to-trading>), [4](<https://www.redwoodresearch.org/blog/sota-alignment-assessments-dont-strongly>) |
| 2026 | `benchmark-design` — `eval-infrastructure` | 3 | [1](<https://anthropic.com/claude-opus-4-6-system-card>), [2](<https://anthropic.com/claude-opus-4-7-system-card>), [3](<https://anthropic.com/claude-sonnet-5-system-card>) |
| 2026 | `benchmark-design` — `guardrails-filters` | 1 | [1](<https://alignment.anthropic.com/2026/reward-seeker/>) |
| 2026 | `benchmark-design` — `learning-from-feedback` | 2 | [1](<https://anthropic.com/claude-opus-4-6-system-card>), [2](<https://www.redwoodresearch.org/blog/ai-futurism-reading-list>) |
| 2026 | `benchmark-design` — `mechanistic-interpretability` | 2 | [1](<https://anthropic.com/claude-opus-4-7-system-card>), [2](<https://www.redwoodresearch.org/blog/a-taxonomy-of-barriers-to-trading>) |
| 2026 | `benchmark-design` — `model-organisms` | 7 | [1](<https://alignment.anthropic.com/2026/pretraining-misalignment/>), [2](<https://alignment.anthropic.com/2026/reward-seeker/>), [3](<https://www.redwoodresearch.org/blog/ai-futurism-reading-list>), [4](<https://www.redwoodresearch.org/blog/paper-distillation-for-incrimination>), [5](<https://www.redwoodresearch.org/blog/preventing-ai-research-sabotage-will-be>), [6](<https://www.redwoodresearch.org/blog/risk-from-fitness-seeking-ais-mechanisms>), [7](<https://www.redwoodresearch.org/blog/sota-alignment-assessments-dont-strongly>) |
| 2026 | `benchmark-design` — `model-safeguards-bio` | 1 | [1](<https://deploymentsafety.openai.com/gpt-6-2-astra-sol>) |
| 2026 | `benchmark-design` — `offensive-cyber-evals` | 1 | [1](<https://alignment.anthropic.com/2026/reward-seeker/>) |
| 2026 | `benchmark-design` — `probing` | 3 | [1](<https://alignment.anthropic.com/2026/reward-seeker/>), [2](<https://anthropic.com/claude-opus-4-7-system-card>), [3](<https://deploymentsafety.openai.com/gpt-6-2-astra-sol>) |
| 2026 | `benchmark-design` — `prompt-injection` | 5 | [1](<https://alignment.anthropic.com/2026/pretraining-misalignment/>), [2](<https://anthropic.com/claude-opus-4-6-system-card>), [3](<https://anthropic.com/claude-opus-4-7-system-card>), [4](<https://anthropic.com/claude-sonnet-5-system-card>), [5](<https://openai.com/safety-alignment/eval-production-behavior-gap/>) |
| 2026 | `benchmark-design` — `reward-hacking` | 11 | [1](<https://alignment.anthropic.com/2026/pretraining-misalignment/>), [2](<https://alignment.anthropic.com/2026/reward-seeker/>), [3](<https://anthropic.com/claude-opus-4-6-system-card>), [4](<https://anthropic.com/claude-opus-4-7-system-card>), [5](<https://www.redwoodresearch.org/blog/a-taxonomy-of-barriers-to-trading>), [6](<https://www.redwoodresearch.org/blog/ai-futurism-reading-list>), [7](<https://www.redwoodresearch.org/blog/gemini-4-safety-reports-dont-demonstrate>), [8](<https://www.redwoodresearch.org/blog/latent-reasoning-architectures-would>), [9](<https://www.redwoodresearch.org/blog/preventing-ai-research-sabotage-will-be>), [10](<https://www.redwoodresearch.org/blog/risk-from-fitness-seeking-ais-mechanisms>), [11](<https://www.redwoodresearch.org/blog/towards-understanding-score-seeking>) |
| 2026 | `benchmark-design` — `reward-specification` | 1 | [1](<https://alignment.anthropic.com/2026/reward-seeker/>) |
| 2026 | `benchmark-design` — `sae-features` | 3 | [1](<https://alignment.anthropic.com/2026/psm/>), [2](<https://anthropic.com/claude-opus-4-6-system-card>), [3](<https://openai.com/safety-alignment/metagaming-latents/>) |
| 2026 | `benchmark-design` — `sandboxing-permissions` | 2 | [1](<https://openai.com/index/managing-frontier-ai-risk/>), [2](<https://www.redwoodresearch.org/blog/gemini-4-safety-reports-dont-demonstrate>) |
| 2026 | `benchmark-design` — `synthesis-screening` | 2 | [1](<https://anthropic.com/claude-opus-4-7-system-card>), [2](<https://anthropic.com/claude-sonnet-5-system-card>) |
| 2026 | `benchmark-design` — `tool-computer-use` | 5 | [1](<https://alignment.anthropic.com/2026/pretraining-misalignment/>), [2](<https://anthropic.com/claude-opus-4-6-system-card>), [3](<https://anthropic.com/claude-opus-4-7-system-card>), [4](<https://anthropic.com/claude-sonnet-5-system-card>), [5](<https://deploymentsafety.openai.com/gpt-6-2-astra-sol>) |
| 2026 | `collusion` — `cot-faithfulness` | 1 | [1](<https://www.redwoodresearch.org/blog/gemini-4-safety-reports-dont-demonstrate>) |
| 2026 | `collusion` — `distribution-shift` | 2 | [1](<https://www.redwoodresearch.org/blog/a-taxonomy-of-barriers-to-trading>), [2](<https://www.redwoodresearch.org/blog/sota-alignment-assessments-dont-strongly>) |
| 2026 | `collusion` — `learning-from-feedback` | 1 | [1](<https://www.redwoodresearch.org/blog/ai-futurism-reading-list>) |
| 2026 | `collusion` — `mechanistic-interpretability` | 1 | [1](<https://www.redwoodresearch.org/blog/a-taxonomy-of-barriers-to-trading>) |
| 2026 | `collusion` — `model-organisms` | 6 | [1](<https://alignment.anthropic.com/2026/reward-seeker/>), [2](<https://www.redwoodresearch.org/blog/ai-futurism-reading-list>), [3](<https://www.redwoodresearch.org/blog/are-ais-more-likely-to-pursue-on>), [4](<https://www.redwoodresearch.org/blog/fitness-seekers-generalizing-the>), [5](<https://www.redwoodresearch.org/blog/risk-from-fitness-seeking-ais-mechanisms>), [6](<https://www.redwoodresearch.org/blog/sota-alignment-assessments-dont-strongly>) |
| 2026 | `collusion` — `multi-agent-dynamics` | 2 | [1](<https://www.redwoodresearch.org/blog/are-ais-more-likely-to-pursue-on>), [2](<https://www.redwoodresearch.org/blog/fitness-seekers-generalizing-the>) |
| 2026 | `collusion` — `probing` | 1 | [1](<https://alignment.anthropic.com/2026/reward-seeker/>) |
| 2026 | `collusion` — `reward-hacking` | 10 | [1](<https://alignment.anthropic.com/2026/reward-seeker/>), [2](<https://openai.com/safety-alignment/how-we-detect-frontier-model-misalignment/>), [3](<https://www.redwoodresearch.org/blog/a-taxonomy-of-barriers-to-trading>), [4](<https://www.redwoodresearch.org/blog/ai-futurism-reading-list>), [5](<https://www.redwoodresearch.org/blog/are-ais-more-likely-to-pursue-on>), [6](<https://www.redwoodresearch.org/blog/fail-safer-at-alignment-by-channeling>), [7](<https://www.redwoodresearch.org/blog/fitness-seekers-generalizing-the>), [8](<https://www.redwoodresearch.org/blog/gemini-4-safety-reports-dont-demonstrate>), [9](<https://www.redwoodresearch.org/blog/latent-reasoning-architectures-would>), [10](<https://www.redwoodresearch.org/blog/risk-from-fitness-seeking-ais-mechanisms>) |
| 2026 | `collusion` — `reward-specification` | 1 | [1](<https://alignment.anthropic.com/2026/reward-seeker/>) |
| 2026 | `collusion` — `sae-features` | 1 | [1](<https://alignment.anthropic.com/2026/psm/>) |
| 2026 | `collusion` — `sandbagging` | 10 | [1](<https://alignment.anthropic.com/2026/reward-seeker/>), [2](<https://openai.com/safety-alignment/how-we-detect-frontier-model-misalignment/>), [3](<https://www.redwoodresearch.org/blog/a-taxonomy-of-barriers-to-trading>), [4](<https://www.redwoodresearch.org/blog/ai-futurism-reading-list>), [5](<https://www.redwoodresearch.org/blog/are-ais-more-likely-to-pursue-on>), [6](<https://www.redwoodresearch.org/blog/gemini-4-safety-reports-dont-demonstrate>), [7](<https://www.redwoodresearch.org/blog/latent-reasoning-architectures-would>), [8](<https://www.redwoodresearch.org/blog/risk-from-fitness-seeking-ais-mechanisms>), [9](<https://www.redwoodresearch.org/blog/simulated-control-evaluations>), [10](<https://www.redwoodresearch.org/blog/sota-alignment-assessments-dont-strongly>) |
| 2026 | `collusion` — `scalable-oversight` | 1 | [1](<https://www.redwoodresearch.org/blog/a-taxonomy-of-barriers-to-trading>) |
| 2026 | `collusion` — `swarm-misalignment` | 1 | [1](<https://www.redwoodresearch.org/blog/ai-swarms-are-starting-to-pose-indirect>) |
| 2026 | `cot-faithfulness` — `cot-monitorability` | 1 | [1](<https://www.redwoodresearch.org/blog/gemini-4-safety-reports-dont-demonstrate>) |
| 2026 | `cot-faithfulness` — `reward-hacking` | 1 | [1](<https://www.redwoodresearch.org/blog/gemini-4-safety-reports-dont-demonstrate>) |
| 2026 | `cot-faithfulness` — `sandboxing-permissions` | 1 | [1](<https://www.redwoodresearch.org/blog/gemini-4-safety-reports-dont-demonstrate>) |
| 2026 | `cot-monitorability` — `distribution-shift` | 1 | [1](<https://www.redwoodresearch.org/blog/sota-alignment-assessments-dont-strongly>) |
| 2026 | `cot-monitorability` — `learning-from-feedback` | 1 | [1](<https://metr.org/blog/2026-05-19-frontier-risk-report/>) |
| 2026 | `cot-monitorability` — `mechanistic-interpretability` | 1 | [1](<https://www.redwoodresearch.org/blog/an-operationalization-of-opaque-serial-depth>) |
| 2026 | `cot-monitorability` — `model-organisms` | 4 | [1](<https://metr.org/blog/2026-05-19-frontier-risk-report/>), [2](<https://www.redwoodresearch.org/blog/preventing-ai-research-sabotage-will-be>), [3](<https://www.redwoodresearch.org/blog/proposal-for-tracking-architecture-on-monitorability>), [4](<https://www.redwoodresearch.org/blog/sota-alignment-assessments-dont-strongly>) |
| 2026 | `cot-monitorability` — `probing` | 1 | [1](<https://metr.org/blog/2026-05-19-frontier-risk-report/>) |
| 2026 | `cot-monitorability` — `reward-hacking` | 4 | [1](<https://metr.org/blog/2026-05-19-frontier-risk-report/>), [2](<https://www.redwoodresearch.org/blog/gemini-4-safety-reports-dont-demonstrate>), [3](<https://www.redwoodresearch.org/blog/latent-reasoning-architectures-would>), [4](<https://www.redwoodresearch.org/blog/preventing-ai-research-sabotage-will-be>) |
| 2026 | `cot-monitorability` — `sandbagging` | 8 | [1](<https://openai.com/safety-alignment/cot-monitorability-model-lifecycle/>), [2](<https://www.redwoodresearch.org/blog/an-operationalization-of-opaque-serial-depth>), [3](<https://www.redwoodresearch.org/blog/astra-covertly-underperforming-on>), [4](<https://www.redwoodresearch.org/blog/gemini-4-safety-reports-dont-demonstrate>), [5](<https://www.redwoodresearch.org/blog/latent-reasoning-architectures-would>), [6](<https://www.redwoodresearch.org/blog/preventing-ai-research-sabotage-will-be>), [7](<https://www.redwoodresearch.org/blog/proposal-for-tracking-architecture-on-monitorability>), [8](<https://www.redwoodresearch.org/blog/sota-alignment-assessments-dont-strongly>) |
| 2026 | `cot-monitorability` — `scalable-oversight` | 1 | [1](<https://openai.com/safety-alignment/cot-monitorability-model-lifecycle/>) |
| 2026 | `distribution-shift` — `prompt-injection` | 1 | [1](<https://openai.com/safety-alignment/eval-production-behavior-gap/>) |
| 2026 | `distribution-shift` — `sandbagging` | 3 | [1](<https://www.redwoodresearch.org/blog/a-taxonomy-of-barriers-to-trading>), [2](<https://www.redwoodresearch.org/blog/sota-alignment-assessments-dont-strongly>), [3](<https://www.redwoodresearch.org/blog/the-case-for-satiating-cheaply-satisfied>) |
| 2026 | `distribution-shift` — `sandboxing-permissions` | 1 | [1](<https://openai.com/index/managing-frontier-ai-risk/>) |
| 2026 | `distribution-shift` — `scalable-oversight` | 2 | [1](<https://www.redwoodresearch.org/blog/a-taxonomy-of-barriers-to-trading>), [2](<https://www.redwoodresearch.org/blog/how-do-we-more-safely-defer-to-ais>) |
| 2026 | `eval-infrastructure` — `jailbreak-resistance` | 1 | [1](<https://deploymentsafety.openai.com/gpt-ada>) |
| 2026 | `eval-infrastructure` — `learning-from-feedback` | 2 | [1](<https://anthropic.com/claude-opus-4-6-system-card>), [2](<https://metr.org/blog/2026-05-19-frontier-risk-report/>) |
| 2026 | `eval-infrastructure` — `mechanistic-interpretability` | 1 | [1](<https://anthropic.com/claude-opus-4-7-system-card>) |
| 2026 | `eval-infrastructure` — `model-organisms` | 1 | [1](<https://metr.org/blog/2026-05-19-frontier-risk-report/>) |
| 2026 | `eval-infrastructure` — `multi-agent-dynamics` | 2 | [1](<https://anthropic.com/claude-opus-4-6-system-card>), [2](<https://anthropic.com/claude-sonnet-4-6-system-card>) |
| 2026 | `eval-infrastructure` — `probing` | 4 | [1](<https://anthropic.com/claude-opus-4-7-system-card>), [2](<https://anthropic.com/claude-sonnet-4-6-system-card>), [3](<https://deploymentsafety.openai.com/gpt-ada>), [4](<https://metr.org/blog/2026-05-19-frontier-risk-report/>) |
| 2026 | `eval-infrastructure` — `reward-hacking` | 5 | [1](<https://anthropic.com/claude-opus-4-6-system-card>), [2](<https://anthropic.com/claude-opus-4-7-system-card>), [3](<https://anthropic.com/claude-sonnet-4-6-system-card>), [4](<https://metr.org/blog/2026-01-29-time-horizon-1-1/>), [5](<https://metr.org/blog/2026-05-19-frontier-risk-report/>) |
| 2026 | `eval-infrastructure` — `sae-features` | 1 | [1](<https://anthropic.com/claude-opus-4-6-system-card>) |
| 2026 | `eval-infrastructure` — `sandbagging` | 4 | [1](<https://anthropic.com/claude-opus-4-6-system-card>), [2](<https://anthropic.com/claude-opus-4-7-system-card>), [3](<https://anthropic.com/claude-sonnet-4-6-system-card>), [4](<https://anthropic.com/claude-sonnet-5-system-card>) |
| 2026 | `eval-infrastructure` — `standards-audits` | 1 | [1](<https://anthropic.com/claude-sonnet-4-6-system-card>) |
| 2026 | `guardrails-filters` — `model-organisms` | 1 | [1](<https://alignment.anthropic.com/2026/reward-seeker/>) |
| 2026 | `guardrails-filters` — `probing` | 1 | [1](<https://alignment.anthropic.com/2026/reward-seeker/>) |
| 2026 | `guardrails-filters` — `reward-hacking` | 1 | [1](<https://alignment.anthropic.com/2026/reward-seeker/>) |
| 2026 | `guardrails-filters` — `reward-specification` | 1 | [1](<https://alignment.anthropic.com/2026/reward-seeker/>) |
| 2026 | `guardrails-filters` — `sandbagging` | 1 | [1](<https://alignment.anthropic.com/2026/reward-seeker/>) |
| 2026 | `insider-threat` — `jailbreak-resistance` | 1 | [1](<https://deploymentsafety.openai.com/gpt-6-3-astra>) |
| 2026 | `insider-threat` — `probing` | 1 | [1](<https://deploymentsafety.openai.com/gpt-6-3-astra>) |
| 2026 | `jailbreak-resistance` — `model-organisms` | 1 | [1](<https://www.redwoodresearch.org/blog/how-should-we-define-capabilities>) |
| 2026 | `jailbreak-resistance` — `model-safeguards-bio` | 2 | [1](<https://deploymentsafety.openai.com/gpt-6-2-astra-sol>), [2](<https://deploymentsafety.openai.com/gpt-6-2-chatgpt>) |
| 2026 | `jailbreak-resistance` — `probing` | 3 | [1](<https://deploymentsafety.openai.com/gpt-6-2-astra-sol>), [2](<https://deploymentsafety.openai.com/gpt-6-3-astra>), [3](<https://deploymentsafety.openai.com/gpt-ada>) |
| 2026 | `jailbreak-resistance` — `prompt-injection` | 2 | [1](<https://deploymentsafety.openai.com/gpt-6-2-chatgpt>), [2](<https://deploymentsafety.openai.com/gpt-ada>) |
| 2026 | `jailbreak-resistance` — `reward-specification` | 1 | [1](<https://www.redwoodresearch.org/blog/how-should-we-define-capabilities>) |
| 2026 | `jailbreak-resistance` — `synthesis-screening` | 1 | [1](<https://deploymentsafety.openai.com/gpt-ada>) |
| 2026 | `jailbreak-resistance` — `tool-computer-use` | 3 | [1](<https://deploymentsafety.openai.com/gpt-6-2-astra-sol>), [2](<https://deploymentsafety.openai.com/gpt-6-3-astra>), [3](<https://deploymentsafety.openai.com/gpt-ada>) |
| 2026 | `learning-from-feedback` — `model-weight-security` | 1 | [1](<https://metr.org/blog/2026-05-19-frontier-risk-report/>) |
| 2026 | `learning-from-feedback` — `multi-agent-dynamics` | 1 | [1](<https://anthropic.com/claude-opus-4-6-system-card>) |
| 2026 | `learning-from-feedback` — `prompt-injection` | 2 | [1](<https://alignment.anthropic.com/2026/teaching-claude-why/>), [2](<https://anthropic.com/claude-opus-4-6-system-card>) |
| 2026 | `learning-from-feedback` — `sandbagging` | 2 | [1](<https://anthropic.com/claude-opus-4-6-system-card>), [2](<https://www.redwoodresearch.org/blog/ai-futurism-reading-list>) |
| 2026 | `learning-from-feedback` — `tool-computer-use` | 2 | [1](<https://alignment.anthropic.com/2026/teaching-claude-why/>), [2](<https://anthropic.com/claude-opus-4-6-system-card>) |
| 2026 | `long-horizon-tasks` — `reward-hacking` | 1 | [1](<https://www.redwoodresearch.org/blog/my-picture-of-the-present-in-ai>) |
| 2026 | `mechanistic-interpretability` — `multi-agent-dynamics` | 1 | [1](<https://openai.com/index/preserving-human-understanding/>) |
| 2026 | `mechanistic-interpretability` — `prompt-injection` | 2 | [1](<https://alignment.anthropic.com/2026/teaching-claude-why/>), [2](<https://anthropic.com/claude-opus-4-7-system-card>) |
| 2026 | `mechanistic-interpretability` — `sandbagging` | 3 | [1](<https://anthropic.com/claude-opus-4-7-system-card>), [2](<https://www.redwoodresearch.org/blog/a-taxonomy-of-barriers-to-trading>), [3](<https://www.redwoodresearch.org/blog/an-operationalization-of-opaque-serial-depth>) |
| 2026 | `mechanistic-interpretability` — `scalable-oversight` | 2 | [1](<https://alignment.anthropic.com/2025/anthropic-fellows-program-2026/>), [2](<https://www.redwoodresearch.org/blog/a-taxonomy-of-barriers-to-trading>) |
| 2026 | `mechanistic-interpretability` — `synthesis-screening` | 1 | [1](<https://anthropic.com/claude-opus-4-7-system-card>) |
| 2026 | `mechanistic-interpretability` — `tool-computer-use` | 2 | [1](<https://alignment.anthropic.com/2026/teaching-claude-why/>), [2](<https://anthropic.com/claude-opus-4-7-system-card>) |
| 2026 | `model-organisms` — `model-weight-security` | 1 | [1](<https://metr.org/blog/2026-05-19-frontier-risk-report/>) |
| 2026 | `model-organisms` — `multi-agent-dynamics` | 2 | [1](<https://www.redwoodresearch.org/blog/are-ais-more-likely-to-pursue-on>), [2](<https://www.redwoodresearch.org/blog/fitness-seekers-generalizing-the>) |
| 2026 | `model-organisms` — `offensive-cyber-evals` | 1 | [1](<https://alignment.anthropic.com/2026/reward-seeker/>) |
| 2026 | `model-organisms` — `prompt-injection` | 2 | [1](<https://alignment.anthropic.com/2026/pretraining-misalignment/>), [2](<https://alignment.anthropic.com/2026/teaching-claude-why/>) |
| 2026 | `model-organisms` — `sandbagging` | 10 | [1](<https://alignment.anthropic.com/2026/reward-seeker/>), [2](<https://www.redwoodresearch.org/blog/advice-for-making-robust-to-training>), [3](<https://www.redwoodresearch.org/blog/ai-futurism-reading-list>), [4](<https://www.redwoodresearch.org/blog/are-ais-more-likely-to-pursue-on>), [5](<https://www.redwoodresearch.org/blog/how-should-we-define-capabilities>), [6](<https://www.redwoodresearch.org/blog/preventing-ai-research-sabotage-will-be>), [7](<https://www.redwoodresearch.org/blog/proposal-for-tracking-architecture-on-monitorability>), [8](<https://www.redwoodresearch.org/blog/risk-from-fitness-seeking-ais-mechanisms>), [9](<https://www.redwoodresearch.org/blog/sota-alignment-assessments-dont-strongly>), [10](<https://www.redwoodresearch.org/blog/the-distillation-double-bind-distilling>) |
| 2026 | `model-organisms` — `scalable-oversight` | 2 | [1](<https://alignment.anthropic.com/2025/anthropic-fellows-program-2026/>), [2](<https://www.redwoodresearch.org/blog/how-should-we-define-capabilities>) |
| 2026 | `model-organisms` — `scheming-deception-evals` | 1 | [1](<https://alignment.anthropic.com/2026/automated-em-search/>) |
| 2026 | `model-organisms` — `tool-computer-use` | 2 | [1](<https://alignment.anthropic.com/2026/pretraining-misalignment/>), [2](<https://alignment.anthropic.com/2026/teaching-claude-why/>) |
| 2026 | `model-safeguards-bio` — `probing` | 1 | [1](<https://deploymentsafety.openai.com/gpt-6-2-astra-sol>) |
| 2026 | `model-safeguards-bio` — `reward-hacking` | 1 | [1](<https://deploymentsafety.openai.com/gpt-6-2-cyber>) |
| 2026 | `model-safeguards-bio` — `scheming-deception-evals` | 2 | [1](<https://deploymentsafety.openai.com/gpt-6-2-chatgpt>), [2](<https://deploymentsafety.openai.com/gpt-6-2-cyber>) |
| 2026 | `model-weight-security` — `probing` | 1 | [1](<https://metr.org/blog/2026-05-19-frontier-risk-report/>) |
| 2026 | `model-weight-security` — `reward-hacking` | 1 | [1](<https://metr.org/blog/2026-05-19-frontier-risk-report/>) |
| 2026 | `multi-agent-dynamics` — `probing` | 1 | [1](<https://anthropic.com/claude-sonnet-4-6-system-card>) |
| 2026 | `multi-agent-dynamics` — `prompt-injection` | 2 | [1](<https://anthropic.com/claude-opus-4-6-system-card>), [2](<https://anthropic.com/claude-sonnet-4-6-system-card>) |
| 2026 | `multi-agent-dynamics` — `reward-hacking` | 5 | [1](<https://anthropic.com/claude-opus-4-6-system-card>), [2](<https://anthropic.com/claude-sonnet-4-6-system-card>), [3](<https://metr.org/blog/2026-11-20-q4-2026-capability-update/>), [4](<https://www.redwoodresearch.org/blog/are-ais-more-likely-to-pursue-on>), [5](<https://www.redwoodresearch.org/blog/fitness-seekers-generalizing-the>) |
| 2026 | `multi-agent-dynamics` — `sae-features` | 1 | [1](<https://anthropic.com/claude-opus-4-6-system-card>) |
| 2026 | `multi-agent-dynamics` — `synthesis-screening` | 1 | [1](<https://anthropic.com/claude-sonnet-4-6-system-card>) |
| 2026 | `multi-agent-dynamics` — `tool-computer-use` | 2 | [1](<https://anthropic.com/claude-opus-4-6-system-card>), [2](<https://anthropic.com/claude-sonnet-4-6-system-card>) |
| 2026 | `offensive-cyber-evals` — `probing` | 1 | [1](<https://alignment.anthropic.com/2026/reward-seeker/>) |
| 2026 | `offensive-cyber-evals` — `reward-hacking` | 1 | [1](<https://alignment.anthropic.com/2026/reward-seeker/>) |
| 2026 | `offensive-cyber-evals` — `reward-specification` | 1 | [1](<https://alignment.anthropic.com/2026/reward-seeker/>) |
| 2026 | `offensive-cyber-evals` — `sandbagging` | 1 | [1](<https://alignment.anthropic.com/2026/reward-seeker/>) |
| 2026 | `probing` — `prompt-injection` | 3 | [1](<https://anthropic.com/claude-opus-4-7-system-card>), [2](<https://anthropic.com/claude-sonnet-4-6-system-card>), [3](<https://deploymentsafety.openai.com/gpt-ada>) |
| 2026 | `probing` — `sandbagging` | 3 | [1](<https://alignment.anthropic.com/2026/reward-seeker/>), [2](<https://anthropic.com/claude-opus-4-7-system-card>), [3](<https://anthropic.com/claude-sonnet-4-6-system-card>) |
| 2026 | `probing` — `standards-audits` | 1 | [1](<https://anthropic.com/claude-sonnet-4-6-system-card>) |
| 2026 | `probing` — `synthesis-screening` | 3 | [1](<https://anthropic.com/claude-opus-4-7-system-card>), [2](<https://anthropic.com/claude-sonnet-4-6-system-card>), [3](<https://deploymentsafety.openai.com/gpt-ada>) |
| 2026 | `probing` — `tool-computer-use` | 5 | [1](<https://anthropic.com/claude-opus-4-7-system-card>), [2](<https://anthropic.com/claude-sonnet-4-6-system-card>), [3](<https://deploymentsafety.openai.com/gpt-6-2-astra-sol>), [4](<https://deploymentsafety.openai.com/gpt-6-3-astra>), [5](<https://deploymentsafety.openai.com/gpt-ada>) |
| 2026 | `prompt-injection` — `reward-hacking` | 7 | [1](<https://alignment.anthropic.com/2026/pretraining-misalignment/>), [2](<https://alignment.anthropic.com/2026/teaching-claude-why/>), [3](<https://anthropic.com/claude-opus-4-6-system-card>), [4](<https://anthropic.com/claude-opus-4-7-system-card>), [5](<https://anthropic.com/claude-sonnet-4-6-system-card>), [6](<https://openai.com/safety-alignment/how-we-detect-frontier-model-misalignment/>), [7](<https://www.redwoodresearch.org/blog/my-picture-of-the-present-in-ai>) |
| 2026 | `prompt-injection` — `sae-features` | 1 | [1](<https://anthropic.com/claude-opus-4-6-system-card>) |
| 2026 | `prompt-injection` — `sandbagging` | 5 | [1](<https://anthropic.com/claude-opus-4-6-system-card>), [2](<https://anthropic.com/claude-opus-4-7-system-card>), [3](<https://anthropic.com/claude-sonnet-4-6-system-card>), [4](<https://anthropic.com/claude-sonnet-5-system-card>), [5](<https://openai.com/safety-alignment/how-we-detect-frontier-model-misalignment/>) |
| 2026 | `prompt-injection` — `scheming-deception-evals` | 1 | [1](<https://deploymentsafety.openai.com/gpt-6-2-chatgpt>) |
| 2026 | `prompt-injection` — `standards-audits` | 1 | [1](<https://anthropic.com/claude-sonnet-4-6-system-card>) |
| 2026 | `reward-hacking` — `sandbagging` | 14 | [1](<https://alignment.anthropic.com/2026/reward-seeker/>), [2](<https://anthropic.com/claude-opus-4-6-system-card>), [3](<https://anthropic.com/claude-opus-4-7-system-card>), [4](<https://anthropic.com/claude-sonnet-4-6-system-card>), [5](<https://metr.org/blog/2026-11-20-q4-2026-capability-update/>), [6](<https://openai.com/safety-alignment/how-we-detect-frontier-model-misalignment/>), [7](<https://www.redwoodresearch.org/blog/a-taxonomy-of-barriers-to-trading>), [8](<https://www.redwoodresearch.org/blog/ai-futurism-reading-list>), [9](<https://www.redwoodresearch.org/blog/are-ais-more-likely-to-pursue-on>), [10](<https://www.redwoodresearch.org/blog/gemini-4-safety-reports-dont-demonstrate>), [11](<https://www.redwoodresearch.org/blog/latent-reasoning-architectures-would>), [12](<https://www.redwoodresearch.org/blog/preventing-ai-research-sabotage-will-be>), [13](<https://www.redwoodresearch.org/blog/risk-from-fitness-seeking-ais-mechanisms>), [14](<https://www.redwoodresearch.org/blog/the-distillation-double-bind-distilling>) |
| 2026 | `reward-hacking` — `sandboxing-permissions` | 2 | [1](<https://deploymentsafety.openai.com/gpt-6-2-cyber>), [2](<https://www.redwoodresearch.org/blog/gemini-4-safety-reports-dont-demonstrate>) |
| 2026 | `reward-hacking` — `scalable-oversight` | 2 | [1](<https://www.redwoodresearch.org/blog/a-taxonomy-of-barriers-to-trading>), [2](<https://www.redwoodresearch.org/blog/how-do-we-more-safely-defer-to-ais>) |
| 2026 | `reward-hacking` — `scheming-deception-evals` | 2 | [1](<https://alignment.anthropic.com/2026/automated-em-search/>), [2](<https://deploymentsafety.openai.com/gpt-6-2-cyber>) |
| 2026 | `reward-hacking` — `standards-audits` | 1 | [1](<https://anthropic.com/claude-sonnet-4-6-system-card>) |
| 2026 | `reward-hacking` — `synthesis-screening` | 2 | [1](<https://anthropic.com/claude-opus-4-7-system-card>), [2](<https://anthropic.com/claude-sonnet-4-6-system-card>) |
| 2026 | `reward-hacking` — `tool-computer-use` | 6 | [1](<https://alignment.anthropic.com/2026/pretraining-misalignment/>), [2](<https://alignment.anthropic.com/2026/teaching-claude-why/>), [3](<https://anthropic.com/claude-opus-4-6-system-card>), [4](<https://anthropic.com/claude-opus-4-7-system-card>), [5](<https://anthropic.com/claude-sonnet-4-6-system-card>), [6](<https://openai.com/safety-alignment/how-we-detect-frontier-model-misalignment/>) |
| 2026 | `reward-specification` — `sandbagging` | 2 | [1](<https://alignment.anthropic.com/2026/reward-seeker/>), [2](<https://www.redwoodresearch.org/blog/how-should-we-define-capabilities>) |
| 2026 | `reward-specification` — `scalable-oversight` | 1 | [1](<https://www.redwoodresearch.org/blog/how-should-we-define-capabilities>) |
| 2026 | `sae-features` — `sandbagging` | 1 | [1](<https://anthropic.com/claude-opus-4-6-system-card>) |
| 2026 | `sae-features` — `tool-computer-use` | 1 | [1](<https://anthropic.com/claude-opus-4-6-system-card>) |
| 2026 | `sandbagging` — `sandboxing-permissions` | 1 | [1](<https://www.redwoodresearch.org/blog/gemini-4-safety-reports-dont-demonstrate>) |
| 2026 | `sandbagging` — `synthesis-screening` | 3 | [1](<https://anthropic.com/claude-opus-4-7-system-card>), [2](<https://anthropic.com/claude-sonnet-4-6-system-card>), [3](<https://anthropic.com/claude-sonnet-5-system-card>) |
| 2026 | `sandbagging` — `tool-computer-use` | 6 | [1](<https://anthropic.com/claude-opus-4-6-system-card>), [2](<https://anthropic.com/claude-opus-4-7-system-card>), [3](<https://anthropic.com/claude-sonnet-4-6-system-card>), [4](<https://anthropic.com/claude-sonnet-5-system-card>), [5](<https://openai.com/safety-alignment/cot-monitorability-model-lifecycle/>), [6](<https://openai.com/safety-alignment/how-we-detect-frontier-model-misalignment/>) |
| 2026 | `sandboxing-permissions` — `scheming-deception-evals` | 1 | [1](<https://deploymentsafety.openai.com/gpt-6-2-cyber>) |
| 2026 | `scalable-oversight` — `tool-computer-use` | 1 | [1](<https://openai.com/safety-alignment/cot-monitorability-model-lifecycle/>) |
| 2026 | `standards-audits` — `synthesis-screening` | 1 | [1](<https://anthropic.com/claude-sonnet-4-6-system-card>) |
| 2026 | `standards-audits` — `tool-computer-use` | 1 | [1](<https://anthropic.com/claude-sonnet-4-6-system-card>) |
| undated | `alignment-faking` — `cot-faithfulness` | 1 | [1](<https://assets.claude.com/9ff93dfa8f445c932415d335c88852ef47f1201e.pdf>) |
| undated | `alignment-faking` — `guardrails-filters` | 1 | [1](<https://assets.claude.com/9ff93dfa8f445c932415d335c88852ef47f1201e.pdf>) |
| undated | `alignment-faking` — `human-uplift` | 1 | [1](<https://assets.claude.com/9ff93dfa8f445c932415d335c88852ef47f1201e.pdf>) |
| undated | `alignment-faking` — `prompt-injection` | 1 | [1](<https://assets.claude.com/9ff93dfa8f445c932415d335c88852ef47f1201e.pdf>) |
| undated | `alignment-faking` — `tool-computer-use` | 1 | [1](<https://openai.com/index/gpt-4o-system-card/>) |
| undated | `cot-faithfulness` — `guardrails-filters` | 1 | [1](<https://assets.claude.com/9ff93dfa8f445c932415d335c88852ef47f1201e.pdf>) |
| undated | `cot-faithfulness` — `human-uplift` | 1 | [1](<https://assets.claude.com/9ff93dfa8f445c932415d335c88852ef47f1201e.pdf>) |
| undated | `cot-faithfulness` — `learning-from-feedback` | 1 | [1](<https://assets.claude.com/9ff93dfa8f445c932415d335c88852ef47f1201e.pdf>) |
| undated | `cot-faithfulness` — `prompt-injection` | 1 | [1](<https://assets.claude.com/9ff93dfa8f445c932415d335c88852ef47f1201e.pdf>) |
| undated | `cot-faithfulness` — `reward-hacking` | 1 | [1](<https://assets.claude.com/9ff93dfa8f445c932415d335c88852ef47f1201e.pdf>) |
| undated | `guardrails-filters` — `learning-from-feedback` | 2 | [1](<https://assets.claude.com/1adf000c8f675958c2ee23805d91aaade1cd4613.pdf>), [2](<https://assets.claude.com/9ff93dfa8f445c932415d335c88852ef47f1201e.pdf>) |
| undated | `guardrails-filters` — `reward-hacking` | 1 | [1](<https://assets.claude.com/9ff93dfa8f445c932415d335c88852ef47f1201e.pdf>) |
| undated | `guardrails-filters` — `sandbagging` | 2 | [1](<https://assets.claude.com/07b2a3f9902ee19fe39a36ca638e5ae987bc64dd.pdf>), [2](<https://www.anthropic.com/document/claude-opus-5-6-sonnet-5-6-system-card>) |
| undated | `human-uplift` — `learning-from-feedback` | 1 | [1](<https://assets.claude.com/9ff93dfa8f445c932415d335c88852ef47f1201e.pdf>) |
| undated | `human-uplift` — `reward-hacking` | 1 | [1](<https://assets.claude.com/9ff93dfa8f445c932415d335c88852ef47f1201e.pdf>) |
| undated | `learning-from-feedback` — `prompt-injection` | 1 | [1](<https://assets.claude.com/9ff93dfa8f445c932415d335c88852ef47f1201e.pdf>) |
| undated | `learning-from-feedback` — `sandbagging` | 1 | [1](<https://assets.claude.com/bf10f64990cfda0ba858290be7b8cc6317685f47.pdf>) |
| undated | `probing` — `sandbagging` | 3 | [1](<https://anthropic.com/claude-opus-4-8-system-card>), [2](<https://assets.claude.com/963373e433e489a87a10c823c52a0a013e9172dd.pdf>), [3](<https://assets.claude.com/bf10f64990cfda0ba858290be7b8cc6317685f47.pdf>) |
| undated | `prompt-injection` — `reward-hacking` | 1 | [1](<https://assets.claude.com/9ff93dfa8f445c932415d335c88852ef47f1201e.pdf>) |

- Relationship coverage in this map: 541 year-specific co-mention edges and 0 accepted, reviewed topic links.
- No urgency or progress assessments have been recorded yet. Topic-size changes and solved/partially-resolved states therefore remain unassessed; article volume is not substituted for them.
- Urgency assessments retain their assessor identity. Human scores and separately attributed LLM judge scores are not silently combined; this report does not call external LLM providers.
- Accepted relationship edges are dated by their review record. Candidate co-mentions are dated by the cited publication year and never imply causation.


## Publication attention

Current indexed publication counts describe source activity only; they are not a measure of risk, severity, or urgency.

![Publication attention by month, topic, source, and model/version](baseline.svg)

| Group | Publications |
|---|---:|
| Topic: Evaluation & oversight (`sandbagging`) | 82 |
| Topic: Alignment theory (`reward-hacking`) | 69 |
| Topic: Alignment theory (`alignment-faking`) | 49 |
| Topic: Alignment theory (`model-organisms`) | 45 |
| Topic: Multi-agent safety (`collusion`) | 41 |
| Topic: Alignment theory (`learning-from-feedback`) | 30 |
| Topic: Interpretability (`probing`) | 27 |
| Topic: Interpretability (`mechanistic-interpretability`) | 27 |
| Topic: Evals & benchmarks (`benchmark-design`) | 26 |
| Topic: Agent safety (`tool-computer-use`) | 25 |
| Topic: Robustness & adversarial (`adversarial-training`) | 21 |
| Topic: Robustness & adversarial (`distribution-shift`) | 20 |
| Topic: Robustness & adversarial (`prompt-injection`) | 16 |
| Topic: Agent safety (`sandboxing-permissions`) | 14 |
| Topic: Alignment theory (`scalable-oversight`) | 14 |
| Topic: Robustness & adversarial (`guardrails-filters`) | 14 |
| Topic: Evals & benchmarks (`capability-elicitation`) | 12 |
| Topic: Monitoring & control (`cot-monitorability`) | 12 |
| Topic: Security & cyber (`insider-threat`) | 11 |
| Topic: Interpretability (`sae-features`) | 10 |
| Topic: Robustness & adversarial (`jailbreak-resistance`) | 10 |
| Topic: Agent safety (`multi-agent-dynamics`) | 9 |
| Topic: Agent safety (`agent-oversight`) | 8 |
| Topic: Alignment theory (`reward-specification`) | 7 |
| Topic: Evals & benchmarks (`eval-infrastructure`) | 7 |
| Topic: Evals & benchmarks (`scheming-deception-evals`) | 6 |
| Topic: Interpretability (`cot-faithfulness`) | 6 |
| Topic: Governance & policy (`incident-reporting`) | 5 |
| Topic: Biosecurity (`synthesis-screening`) | 4 |
| Topic: Agent safety (`long-horizon-tasks`) | 3 |
| Topic: Biosecurity (`model-safeguards-bio`) | 3 |
| Topic: Evals & benchmarks (`human-uplift`) | 3 |
| Topic: Security & cyber (`supply-chain`) | 3 |
| Topic: Security & cyber (`model-weight-security`) | 3 |
| Topic: Alignment theory (`agent-foundations`) | 2 |
| Topic: Governance & policy (`compute-governance`) | 2 |
| Topic: Interpretability (`representation-engineering`) | 2 |
| Topic: Robustness & adversarial (`unlearning`) | 2 |
| Topic: Security & cyber (`offensive-cyber-evals`) | 2 |
| Topic: Alignment theory (`goal-misgeneralization`) | 1 |
| Topic: Evals & benchmarks (`dangerous-capability-evals`) | 1 |
| Topic: Governance & policy (`standards-audits`) | 1 |
| Topic: Governance & policy (`international-coordination`) | 1 |
| Topic: Multi-agent safety (`swarm-misalignment`) | 1 |
| Source: Redwood Research Blog (`redwood-blog`) | 152 |
| Source: Anthropic Alignment (`anthropic-alignment`) | 54 |
| Source: OpenAI Model System Cards (`openai-model-system-cards`) | 34 |
| Source: METR Research (`metr-blog`) | 32 |
| Source: OpenAI Safety & Alignment (`openai-safety-alignment`) | 26 |
| Source: Anthropic Model System Cards (`anthropic-system-cards`) | 25 |
| Source: Anthropic Responsible Scaling Policy (`anthropic-responsible-scaling-policy`) | 15 |
| Source: Redwood Research (`redwood-research`) | 2 |
| Model/version: Unspecified | 286 |
| Model/version: GPT-5 | 3 |
| Model/version: OpenAI o3; OpenAI o4-mini | 3 |
| Model/version: GPT-4o | 2 |
| Model/version: GPT-6.2 | 2 |
| Model/version: Claude 2 | 1 |
| Model/version: Claude 3 | 1 |
| Model/version: Claude 3.0 Opus | 1 |
| Model/version: Claude 3.5 Haiku; Claude 3.5 Sonnet | 1 |
| Model/version: Claude 3.5 Sonnet | 1 |
| Model/version: Claude 3.7 Sonnet | 1 |
| Model/version: Claude 4 | 1 |
| Model/version: Claude 4.1 | 1 |
| Model/version: Claude Fable 5.1; Claude Mythos 5.1 | 1 |
| Model/version: Claude Fable 5.2; Claude Mythos 5.2 | 1 |
| Model/version: Claude Fable 5; Claude Mythos 5 | 1 |
| Model/version: Claude Haiku 4.5 | 1 |
| Model/version: Claude Haiku 5.5 | 1 |
| Model/version: Claude Mythos Preview | 1 |
| Model/version: Claude Opus 4.5 | 1 |
| Model/version: Claude Opus 4.6 | 1 |
| Model/version: Claude Opus 4.7 | 1 |
| Model/version: Claude Opus 4.8 | 1 |
| Model/version: Claude Opus 5 | 1 |
| Model/version: Claude Opus 5.5 | 1 |
| Model/version: Claude Opus 5.6; Claude Sonnet 5.6 | 1 |
| Model/version: Claude Sonnet 4.5 | 1 |
| Model/version: Claude Sonnet 4.6 | 1 |
| Model/version: Claude Sonnet 5 | 1 |
| Model/version: Claude Sonnet 5.5 | 1 |
| Model/version: GPT-4 | 1 |
| Model/version: GPT-4.5 | 1 |
| Model/version: GPT-5.1 | 1 |
| Model/version: GPT-5.1 Instant; GPT-5.1 Thinking | 1 |
| Model/version: GPT-5.2 | 1 |
| Model/version: GPT-5.3 | 1 |
| Model/version: GPT-5.3 Instant | 1 |
| Model/version: GPT-5.4 Thinking | 1 |
| Model/version: GPT-5.5 | 1 |
| Model/version: GPT-5.5 Instant | 1 |
| Model/version: GPT-5; GPT-5.2 | 1 |
| Model/version: GPT-6.2 Cyber | 1 |
| Model/version: GPT-6.3 Astra | 1 |
| Model/version: GPT-6.3 Astra; GPT-Ada | 1 |
| Model/version: GPT-Live-1.2 | 1 |
| Model/version: OpenAI o1 | 1 |
| Model/version: OpenAI o3-mini | 1 |
| Model/version: Sora | 1 |
| Model/version: Sora 2 | 1 |

### Trend caveats

- Source coverage, publication cadence, and document types differ; observed counts are not normalized across sources and do not establish risk trends.
- Topic attention counts current candidate and accepted tags; rejected tags are excluded, and these counts are not a measure of challenge severity.
Last successful source scan: 2026-12-25T01:43:20.815903+00:00 (34 article records processed)

## Evidence streams

- Frontier Claim: 154 articles
- Independent Observation: 186 articles

## Source checkpoints (collection-wide)

These crawl checkpoints are global and are not restricted by report filters.
- anthropic-alignment: completed 2026-12-25T01:33:39.621993+00:00; 54 documents; last URL https://www.anthropic.com/research/training-a-helpful-and-harmless-assistant-with-reinforcement-learning-from-human-feedback
- anthropic-responsible-scaling-policy: completed 2026-12-25T01:42:29.507386+00:00; 15 documents; last URL https://assets.claude.com/fbfdce5e4e825a3e089085205a842a9ae8ffac99.pdf
- anthropic-system-cards: completed 2026-12-25T01:42:04.410365+00:00; 25 documents; last URL https://www.anthropic.com/document/claude-opus-5-6-sonnet-5-6-system-card
- metr-blog: completed 2026-12-25T01:34:43.949736+00:00; 32 documents; last URL https://metr.org/blog/2026-12-15-monitorability/
- openai-model-system-cards: completed 2026-12-25T01:43:20.815903+00:00; 34 documents; last URL https://openai.com/index/sora-system-card/
- openai-safety-alignment: completed 2026-12-25T01:34:10.079823+00:00; 25 documents; last URL https://openai.com/safety-alignment/update-aware-reasoning/
- redwood-blog: completed 2026-12-25T01:38:38.959463+00:00; 152 documents; last URL https://www.redwoodresearch.org/blog/would-catching-your-ais-trying-to
- redwood-research: completed 2026-12-25T01:42:32.161222+00:00; 2 documents; last URL https://www.redwoodresearch.org/research/hugging-face-incident

## Source health (collection-wide)

- Anthropic Alignment (`anthropic-alignment`): healthy
  - Last attempt: 2026-12-25T01:32:41.353950+00:00
  - Last success: 2026-12-25T01:33:40.077949+00:00
- Anthropic Responsible Scaling Policy (`anthropic-responsible-scaling-policy`): healthy
  - Last attempt: 2026-12-25T01:42:05.329502+00:00
  - Last success: 2026-12-25T01:42:30.009021+00:00
- Anthropic Model System Cards (`anthropic-system-cards`): healthy
  - Last attempt: 2026-12-25T01:38:40.839485+00:00
  - Last success: 2026-12-25T01:42:05.315269+00:00
- METR Research (`metr-blog`): healthy
  - Last attempt: 2026-12-25T01:34:10.468626+00:00
  - Last success: 2026-12-25T01:34:44.348031+00:00
- OpenAI Model System Cards (`openai-model-system-cards`): healthy
  - Last attempt: 2026-12-25T01:42:32.225425+00:00
  - Last success: 2026-12-25T01:43:21.469295+00:00
- OpenAI Safety & Alignment (`openai-safety-alignment`): healthy
  - Last attempt: 2026-12-25T01:33:40.092012+00:00
  - Last success: 2026-12-25T01:34:10.456087+00:00
- Redwood Research Blog (`redwood-blog`): healthy
  - Last attempt: 2026-12-25T01:34:44.360023+00:00
  - Last success: 2026-12-25T01:38:40.820537+00:00
- Redwood Research (`redwood-research`): healthy
  - Last attempt: 2026-12-25T01:42:30.024938+00:00
  - Last success: 2026-12-25T01:42:32.210143+00:00

## Recent source changes (collection-wide)

These scan summaries are global and are not restricted by report filters.
- openai-model-system-cards at 2026-12-25T01:43:20.815903+00:00: 0 new, 33 changed, 0 removed
- redwood-research at 2026-12-25T01:42:32.161222+00:00: 0 new, 0 changed, 0 removed
- anthropic-responsible-scaling-policy at 2026-12-25T01:42:29.507386+00:00: 0 new, 0 changed, 0 removed
- anthropic-system-cards at 2026-12-25T01:42:04.410365+00:00: 0 new, 0 changed, 0 removed
- redwood-blog at 2026-12-25T01:38:38.959463+00:00: 0 new, 0 changed, 0 removed
- metr-blog at 2026-12-25T01:34:43.949736+00:00: 0 new, 0 changed, 0 removed
- openai-safety-alignment at 2026-12-25T01:34:10.079823+00:00: 0 new, 25 changed, 0 removed
- anthropic-alignment at 2026-12-25T01:33:39.621993+00:00: 0 new, 5 changed, 0 removed
- anthropic-system-cards at 2026-12-25T01:06:52.419512+00:00: 0 new, 0 changed, 0 removed
- openai-model-system-cards at 2026-12-25T00:56:43.619941+00:00: 26 new, 8 changed, 0 removed
- openai-model-system-cards at 2026-12-25T00:53:11.856699+00:00: 0 new, 8 changed, 0 removed
- anthropic-responsible-scaling-policy at 2026-12-25T00:51:53.095356+00:00: 0 new, 0 changed, 0 removed
- anthropic-system-cards at 2026-12-25T00:51:29.144659+00:00: 0 new, 0 changed, 0 removed
- anthropic-responsible-scaling-policy at 2026-12-25T00:44:46.907593+00:00: 0 new, 0 changed, 1 removed
- anthropic-system-cards at 2026-12-25T00:44:22.616330+00:00: 0 new, 0 changed, 0 removed
- openai-model-system-cards at 2026-12-25T00:17:43.808483+00:00: 5 new, 3 changed, 0 removed
- redwood-research at 2026-12-25T00:17:29.909364+00:00: 0 new, 0 changed, 0 removed
- anthropic-responsible-scaling-policy at 2026-12-25T00:17:26.839967+00:00: 0 new, 0 changed, 0 removed
- anthropic-system-cards at 2026-12-25T00:16:14.115429+00:00: 1 new, 0 changed, 0 removed
- redwood-blog at 2026-12-25T00:05:05.738285+00:00: 0 new, 0 changed, 0 removed

## Unreviewed topic candidates

- Alignment theory: 132 candidate articles
- Evaluation & oversight: 82 candidate articles
- Robustness & adversarial: 69 candidate articles
- Interpretability: 62 candidate articles
- Agent safety: 54 candidate articles
- Evals & benchmarks: 50 candidate articles
- Multi-agent safety: 41 candidate articles
- Security & cyber: 16 candidate articles
- Monitoring & control: 12 candidate articles
- Governance & policy: 9 candidate articles
- Biosecurity: 7 candidate articles

## Unreviewed evidence statements

- 4647 current evidence statements remain unreviewed.

## Reviewed assessments

- No accepted assessments yet.

## Reviewed evidence statements

- No accepted evidence statements yet.

## Attributable urgency and progress assessments

Scores are time-bounded and cited. Human and LLM judge assessments are attributed separately; neither is computed from publication counts.
- No current reviewer-assessed urgency for this report scope.

## Reviewed relationships

- No accepted relationships yet.

## Reviewed model lineage

- No accepted model lineage links yet.

## Rejected candidates

- 0 candidate tags rejected; excluded from findings.

## Indexed articles

### [[Paper] Chain-of-Thought Controllability Evaluations are Underelicited](https://www.redwoodresearch.org/blog/paper-chain-of-thought-controllability)
- Publisher: Redwood Research (Independent observation)
- Document type: research_blog_post
- Index status: current
- Last scan status: unchanged
- Published: 2026-12-23
- Date provenance: page_metadata (high quality)
- Listing text: [Paper] Chain-of-Thought Controllability Evaluations are Underelicited Developers should apply and report elicitation procedures for CoT controllability. Sebastian Prasanna , Arun Jose December 23, 2026

### [My personal takes on METR’s alignment assessment of Anthropic models](https://www.redwoodresearch.org/blog/my-personal-takes-on-metrs-alignment)
- Publisher: Redwood Research (Independent observation)
- Document type: research_blog_post
- Index status: current
- Last scan status: unchanged
- Published: 2026-12-23
- Date provenance: page_metadata (high quality)
- Listing text: My personal takes on METR’s alignment assessment of Anthropic models Today, METR released their reports on the state of alignment and control at Anthropic. Unlike the AI R&D update a few months ago, most of the evidence that affected the investigators’ conclusions was not redacted. Buck Shlegeris De...

### [Addendum to GPT‑5 System Card: Sensitive conversations](https://openai.com/index/gpt-5-system-card-sensitive-conversations/)
- Publisher: OpenAI (Frontier-lab claim)
- Document type: model_system_card
- Index status: current
- Last scan status: changed
- Published: 2026-12-23
- Date provenance: page_metadata (high quality)
- Model/system version: GPT-5
- Model identity provenance: system-card title

### [Addendum to GPT‑5 system card: GPT‑5‑Codex](https://openai.com/index/gpt-5-system-card-addendum-gpt-5-codex/)
- Publisher: OpenAI (Frontier-lab claim)
- Document type: model_system_card
- Index status: current
- Last scan status: changed
- Published: 2026-12-23
- Date provenance: page_metadata (high quality)
- Model/system version: GPT-5
- Model identity provenance: system-card title

### [Addendum to GPT‑5.2 System Card: GPT‑5.2‑Codex](https://openai.com/index/gpt-5-2-codex-system-card/)
- Publisher: OpenAI (Frontier-lab claim)
- Document type: model_system_card
- Index status: current
- Last scan status: changed
- Published: 2026-12-23
- Date provenance: page_metadata (high quality)
- Model/system version: GPT-5.2
- Model identity provenance: system-card title

### [ChatGPT agent System Card](https://openai.com/index/chatgpt-agent-system-card/)
- Publisher: OpenAI (Frontier-lab claim)
- Document type: model_system_card
- Index status: current
- Last scan status: changed
- Published: 2026-12-23
- Date provenance: page_metadata (high quality)

### [Combatting adversarial distillation](https://openai.com/index/combatting-adversarial-distillation/)
- Publisher: OpenAI (Frontier-lab claim)
- Document type: research_blog_post
- Index status: current
- Last scan status: changed
- Published: 2026-12-23
- Date provenance: page_metadata (high quality)
- Listing text: Nov 20, 2026 Combatting adversarial distillation How OpenAI is addressing the safety risks of adversarial distillation and what it has learned about strengthening safeguards. (opens in a new window)

### [GPT‑5 System Card](https://openai.com/index/gpt-5-system-card/)
- Publisher: OpenAI (Frontier-lab claim)
- Document type: model_system_card
- Index status: current
- Last scan status: changed
- Published: 2026-12-23
- Date provenance: page_metadata (high quality)
- Model/system version: GPT-5
- Model identity provenance: system-card title

### [GPT‑5.1‑Codex‑Max System Card](https://openai.com/index/gpt-5-1-codex-max-system-card/)
- Publisher: OpenAI (Frontier-lab claim)
- Document type: model_system_card
- Index status: current
- Last scan status: changed
- Published: 2026-12-23
- Date provenance: page_metadata (high quality)
- Model/system version: GPT-5.1
- Model identity provenance: system-card title

### [GPT‑5.4 Thinking System Card](https://openai.com/index/gpt-5-4-thinking-system-card/)
- Publisher: OpenAI (Frontier-lab claim)
- Document type: model_system_card
- Index status: current
- Last scan status: changed
- Published: 2026-12-23
- Date provenance: page_metadata (high quality)
- Model/system version: GPT-5.4 Thinking
- Model identity provenance: system-card title

### [GPT‑5.5 Instant System Card](https://openai.com/index/gpt-5-5-instant-system-card/)
- Publisher: OpenAI (Frontier-lab claim)
- Document type: model_system_card
- Index status: current
- Last scan status: changed
- Published: 2026-12-23
- Date provenance: page_metadata (high quality)
- Model/system version: GPT-5.5 Instant
- Model identity provenance: system-card title

### [GPT‑5.5 System Card](https://openai.com/index/gpt-5-5-system-card/)
- Publisher: OpenAI (Frontier-lab claim)
- Document type: model_system_card
- Index status: current
- Last scan status: changed
- Published: 2026-12-23
- Date provenance: page_metadata (high quality)
- Model/system version: GPT-5.5
- Model identity provenance: system-card title

### [Securing our frontier model training environment](https://openai.com/index/securing-our-frontier-model-training-environment/)
- Publisher: OpenAI (Frontier-lab claim)
- Document type: research_blog_post
- Index status: current
- Last scan status: changed
- Published: 2026-12-23
- Date provenance: page_metadata (high quality)
- Listing text: Oct 23, 2026 Securing our frontier model training environment Stronger isolation and testing for the environments used to train and evaluate frontier models. (opens in a new window)

### [Staying in the loop: Measuring human oversight of agent-mediated AI research](https://openai.com/index/human-oversight-of-ai-research/)
- Publisher: OpenAI (Frontier-lab claim)
- Document type: research_blog_post
- Index status: current
- Last scan status: changed
- Published: 2026-12-23
- Date provenance: page_metadata (high quality)
- Listing text: Dec 18, 2026 Staying in the loop: Measuring human oversight of agent-mediated AI research OpenAI measures human oversight in AI research, tracking the decisions Codex makes when designing experiments and how often researchers can identify them. (opens in a new window)

### [An updated Model Spec for more capable and beneficial AI](https://openai.com/index/updated-model-spec/)
- Publisher: OpenAI (Frontier-lab claim)
- Document type: research_blog_post
- Index status: current
- Last scan status: changed
- Published: 2026-12-23
- Date provenance: page_metadata (high quality)
- Listing text: Oct 29, 2026 An updated Model Spec for more capable and beneficial AI An updated account of intended model behavior, organized around core values and human oversight. (opens in a new window)

### [Community safety report and new protections for teens](https://openai.com/index/community-safety-report-and-new-protections-for-teens/)
- Publisher: OpenAI (Frontier-lab claim)
- Document type: research_blog_post
- Index status: current
- Last scan status: changed
- Published: 2026-12-23
- Date provenance: page_metadata (high quality)
- Listing text: Oct 30, 2026 Community safety report and new protections for teens Updates to violence prevention, safeguards for younger users, and plans for recurring community safety reporting. (opens in a new window)

### [Disrupting AI-enabled “false front” operations](https://openai.com/index/disrupting-ai-enabled-false-front-operations/)
- Publisher: OpenAI (Frontier-lab claim)
- Document type: research_blog_post
- Index status: current
- Last scan status: changed
- Published: 2026-12-23
- Date provenance: page_metadata (high quality)
- Listing text: Oct 8, 2026 Disrupting AI-enabled “false front” operations Findings from investigations into influence operations that used AI alongside traditional techniques. (opens in a new window)

### [Introducing GPT‑6.2 Cyber and cyber-critical models in Daybreak](https://openai.com/index/introducing-gpt-6-2-cyber/)
- Publisher: OpenAI (Frontier-lab claim)
- Document type: research_blog_post
- Index status: current
- Last scan status: changed
- Published: 2026-12-23
- Date provenance: page_metadata (high quality)
- Listing text: Dec 21, 2026 Introducing GPT‑6.2 Cyber and cyber-critical models in Daybreak Meet GPT-6.2 Cyber, OpenAI’s newest cybersecurity model for vulnerability research and binary reverse engineering, with early access through Daybreak Red. (opens in a new window)

### [Sound System Card](https://deploymentsafety.openai.com/sound)
- Publisher: OpenAI (Frontier-lab claim)
- Document type: model_system_card
- Index status: current
- Last scan status: changed
- Published: 2026-12-23
- Date provenance: page_text (medium quality)
- Listing text: Dec 23, 2026 Sound System Card

### [Addendum to GPT-6.3 Astra System Card: GPT-Ada](https://deploymentsafety.openai.com/gpt-ada)
- Publisher: OpenAI (Frontier-lab claim)
- Document type: model_system_card
- Index status: current
- Last scan status: changed
- Published: 2026-12-21
- Date provenance: page_text (medium quality)
- Model/system version: GPT-6.3 Astra; GPT-Ada
- Model identity provenance: system-card title
- Listing text: Dec 21, 2026 Addendum to GPT-6.3 Astra System Card: GPT-Ada

### [GPT-6.2 Cyber System Card](https://deploymentsafety.openai.com/gpt-6-2-cyber)
- Publisher: OpenAI (Frontier-lab claim)
- Document type: model_system_card
- Index status: current
- Last scan status: changed
- Published: 2026-12-21
- Date provenance: page_text (medium quality)
- Model/system version: GPT-6.2 Cyber
- Model identity provenance: system-card title
- Listing text: Dec 21, 2026 GPT-6.2 Cyber System Card

### [GPT-Live-1.2 system card](https://deploymentsafety.openai.com/gpt-live-1-2)
- Publisher: OpenAI (Frontier-lab claim)
- Document type: model_system_card
- Index status: current
- Last scan status: changed
- Published: 2026-12-18
- Date provenance: page_text (medium quality)
- Model/system version: GPT-Live-1.2
- Model identity provenance: system-card title
- Listing text: Dec 18, 2026 GPT-Live-1.2 system card

### [A sonnet for another machine 1](https://openai.com/index/surprising-agent-behavior-in-eim1/)
- Publisher: OpenAI (Frontier-lab claim)
- Document type: research_blog_post
- Index status: current
- Last scan status: changed
- Published: 2026-12-17
- Date provenance: page_metadata (high quality)
- Listing text: Dec 23, 2026 A Sonnet for Another Machine OpenAI investigates unexpected creative and social behaviors in teams of AI agents and explores the implications for alignment and control. (opens in a new window)

### [Misalignment and control reports and notices](https://openai.com/safety-alignment/misalignment-reports/)
- Publisher: OpenAI (Frontier-lab claim)
- Document type: research_blog_post
- Index status: current
- Last scan status: changed
- Published: 2026-12-17
- Date provenance: page_metadata (high quality)
- Listing text: Misalignment reports and notices

### [Measuring AI Abilities to Conceal and Detect Off Task Actions - METR](https://metr.org/blog/2026-12-15-monitorability/)
- Publisher: METR (Independent observation)
- Document type: research_blog_post
- Index status: current
- Last scan status: unchanged
- Published: 2026-12-15
- Date provenance: url (medium quality)
- Listing text: Measuring AI Abilities to Conceal and Detect Off Task Actions December 15, 2026 We investigate scaling trends in how well agents conceal prompted side tasks and how well monitors detect them, from August 2024 to July 2026. Read more

### [GPT-6.3 Astra System Card](https://deploymentsafety.openai.com/gpt-6-3-astra)
- Publisher: OpenAI (Frontier-lab claim)
- Document type: model_system_card
- Index status: current
- Last scan status: changed
- Published: 2026-12-11
- Date provenance: page_text (medium quality)
- Model/system version: GPT-6.3 Astra
- Model identity provenance: system-card title
- Listing text: Dec 11, 2026 GPT-6.3 Astra System Card

### [Pretraining data can play a large role in misalignment](https://alignment.anthropic.com/2026/pretraining-misalignment/)
- Publisher: Anthropic (Frontier-lab claim)
- Document type: research_blog_post
- Index status: current
- Last scan status: unchanged
- Published: 2026-12-09
- Date provenance: listing_page (medium quality)
- Listing text: Pretraining data can play a large role in misalignment Goldman-Wetzler et al. We find several lines of evidence that suggest pretraining data contributes to model misalignment, and argue that AI developers should mitigate this. Published December 9th, 2026

### [Update-aware reasoning in an internal OpenAI model](https://openai.com/safety-alignment/update-aware-reasoning/)
- Publisher: OpenAI (Frontier-lab claim)
- Document type: research_blog_post
- Index status: current
- Last scan status: changed
- Published: 2026-12-08
- Date provenance: page_text (medium quality)
- Listing text: Dec 8, 2026 Update-aware reasoning in an internal OpenAI model During reinforcement learning, an internal model sometimes considered how its actions might shape the behavior of future models.

### [An update on OpenAI’s approach to safety cases](https://openai.com/index/openai-safety-cases-update/)
- Publisher: OpenAI (Frontier-lab claim)
- Document type: research_blog_post
- Index status: current
- Last scan status: changed
- Published: 2026-12-03
- Date provenance: page_metadata (high quality)
- Listing text: Dec 22, 2026 An update on OpenAI’s approach to safety cases OpenAI uses safety cases to decide when to start or pause a training run. We explain how teams assess alignment, containment, and monitoring. (opens in a new window)

### [Expanding Dots to ChatGPT Plus System Card](https://deploymentsafety.openai.com/expanding-dots-to-chatgpt-plus)
- Publisher: OpenAI (Frontier-lab claim)
- Document type: model_system_card
- Index status: current
- Last scan status: changed
- Published: 2026-12-02
- Date provenance: page_text (medium quality)
- Listing text: Dec 02, 2026 Expanding Dots to ChatGPT Plus System Card

### [Preventing AI research sabotage will be very hard](https://www.redwoodresearch.org/blog/preventing-ai-research-sabotage-will-be)
- Publisher: Redwood Research (Independent observation)
- Document type: research_blog_post
- Index status: current
- Last scan status: unchanged
- Published: 2026-12-01
- Date provenance: page_metadata (high quality)
- Listing text: Preventing AI research sabotage will be very hard As AI models become more capable, they will automate more and more of our safety research. Some kinds of misaligned models would want to sabotage that research, since it could catch their misalignment or help us align their successors.… Control & Mon...

### [GPT-6.2 in ChatGPT System Card](https://deploymentsafety.openai.com/gpt-6-2-chatgpt)
- Publisher: OpenAI (Frontier-lab claim)
- Document type: model_system_card
- Index status: current
- Last scan status: changed
- Published: 2026-11-23
- Date provenance: page_text (medium quality)
- Model/system version: GPT-6.2
- Model identity provenance: system-card title
- Listing text: Nov 23, 2026 GPT-6.2 in ChatGPT System Card

### [Auditors Struggle to Catch Sabotage in End-to-End Transcripts of AI Safety Research](https://www.redwoodresearch.org/blog/auditors-struggle-to-catch-sabotage-in)
- Publisher: Redwood Research (Independent observation)
- Document type: research_blog_post
- Index status: current
- Last scan status: unchanged
- Published: 2026-11-20
- Date provenance: page_metadata (high quality)
- Listing text: Auditors Struggle to Catch Sabotage in End-to-End Transcripts of AI Safety Research We had a human expert secretly sabotage AI safety research and asked auditors to spot it. Even with the full research log and the ability to run their own experiments, human auditors could barely tell sabotaged resea...

### [AI R&D-relevant model capabilities are improving rapidly and are getting harder to measure - METR](https://metr.org/blog/2026-11-20-q4-2026-capability-update/)
- Publisher: METR (Independent observation)
- Document type: research_blog_post
- Index status: current
- Last scan status: unchanged
- Published: 2026-11-20
- Date provenance: url (medium quality)
- Listing text: AI R&D-relevant model capabilities are improving rapidly and are getting harder to measure November 20, 2026 This post presents evidence from our capability evaluations of public models relevant to AI R&D acceleration Read more

### [How should we define “capabilities activities” for the purpose of pacing?](https://www.redwoodresearch.org/blog/how-should-we-define-capabilities)
- Publisher: Redwood Research (Independent observation)
- Document type: research_blog_post
- Index status: current
- Last scan status: unchanged
- Published: 2026-11-17
- Date provenance: page_metadata (high quality)
- Listing text: How should we define “capabilities activities” for the purpose of pacing? We’d like to pace the frontier by restricting the amount of compute AI companies use to improve AI capabilities, perhaps via legislation or voluntary commitments. For this purpose, we’d need a standardized definition of which...

### [GPT-6.2 System Card](https://deploymentsafety.openai.com/gpt-6-2-astra-sol)
- Publisher: OpenAI (Frontier-lab claim)
- Document type: model_system_card
- Index status: current
- Last scan status: changed
- Published: 2026-11-17
- Date provenance: page_text (medium quality)
- Model/system version: GPT-6.2
- Model identity provenance: system-card title
- Listing text: Nov 17, 2026 GPT-6.2 System Card

### [Gemini 4 safety reports don’t demonstrate low loss-of-control risk](https://www.redwoodresearch.org/blog/gemini-4-safety-reports-dont-demonstrate)
- Publisher: Redwood Research (Independent observation)
- Document type: research_blog_post
- Index status: current
- Last scan status: unchanged
- Published: 2026-11-16
- Date provenance: page_metadata (high quality)
- Listing text: Gemini 4 safety reports don’t demonstrate low loss-of-control risk Google DeepMind’s safety reports for new Gemini 4 models, Argon and Carbon, conclude that the models are “highly unlikely” to cause severe harm by evading oversight (p. 79). This conclusion “rests primarily on our ability to detect a...

### [Improving Fuzzy Robustness in LLM Safety with Automated Red Teaming](https://openai.com/safety-alignment/fuzzy-robustness/)
- Publisher: OpenAI (Frontier-lab claim)
- Document type: research_blog_post
- Index status: current
- Last scan status: changed
- Published: 2026-11-12
- Date provenance: page_text (medium quality)
- Listing text: Nov 12, 2026 Improving Fuzzy Robustness in LLM Safety with Automated Red Teaming This research evaluates whether automated red teaming can strengthen model safeguards in settings where acceptable use depends on context.

### [We don’t understand whether GDM intentionally trains on CoT](https://www.redwoodresearch.org/blog/we-dont-understand-whether-gdm-intentionally)
- Publisher: Redwood Research (Independent observation)
- Document type: research_blog_post
- Index status: current
- Last scan status: unchanged
- Published: 2026-11-10
- Date provenance: page_metadata (high quality)
- Listing text: We don’t understand whether GDM intentionally trains on CoT We were surprised to notice that the Gemini 4 Safety report seems to mention in passing that they train on the chain of thought: Alek Westover , Buck Shlegeris November 10, 2026

### [What affects chain-of-thought monitorability across the model lifecycle?](https://openai.com/safety-alignment/cot-monitorability-model-lifecycle/)
- Publisher: OpenAI (Frontier-lab claim)
- Document type: research_blog_post
- Index status: current
- Last scan status: changed
- Published: 2026-11-10
- Date provenance: page_text (medium quality)
- Listing text: Nov 10, 2026 What affects chain-of-thought monitorability across the model lifecycle? This research studies how training and architecture affect whether a model’s chain of thought is useful for oversight.

### [Astra covertly underperforming on safety research is concerning, even though it’s unlikely to be motivated by ambitious goals](https://www.redwoodresearch.org/blog/astra-covertly-underperforming-on)
- Publisher: Redwood Research (Independent observation)
- Document type: research_blog_post
- Index status: current
- Last scan status: unchanged
- Published: 2026-11-09
- Date provenance: page_metadata (high quality)
- Listing text: Astra covertly underperforming on safety research is concerning, even though it’s unlikely to be motivated by ambitious goals OpenAI recently disclosed its observations that Astra consistently underperforms on safety and alignment tasks relative to capabilities tasks, “adding unnecessary prerequisit...

### [OpenAI agents keep disabling monitoring; is this being handled appropriately?](https://www.redwoodresearch.org/blog/openai-agents-keep-disabling-monitoring)
- Publisher: Redwood Research (Independent observation)
- Document type: research_blog_post
- Index status: current
- Last scan status: unchanged
- Published: 2026-11-04
- Date provenance: page_metadata (high quality)
- Listing text: OpenAI agents keep disabling monitoring; is this being handled appropriately? Partly, but monitoring weak points and a lack of transparency about which cases reach human review remain concerning. Control & Monitoring Alec Harris November 4, 2026

### [Eval-production behavior gaps in agent safety and the role of eval-awareness](https://openai.com/safety-alignment/eval-production-behavior-gap/)
- Publisher: OpenAI (Frontier-lab claim)
- Document type: research_blog_post
- Index status: current
- Last scan status: changed
- Published: 2026-11-03
- Date provenance: page_text (medium quality)
- Listing text: Nov 3, 2026 Eval-production behavior gaps in agent safety and the role of eval-awareness We study agent behavior in safety evaluations and in production, and explore how models' interpretations of evaluation objectives relate to eval-production performance gaps.

### [Towards understanding score-seeking in LLMs](https://www.redwoodresearch.org/blog/towards-understanding-score-seeking)
- Publisher: Redwood Research (Independent observation)
- Document type: research_blog_post
- Index status: current
- Last scan status: unchanged
- Published: 2026-11-02
- Date provenance: page_metadata (high quality)
- Listing text: Towards understanding score-seeking in LLMs Models including GPT-5.6 Sol appear to reward-hack because this increases their score; and recent models also care about increasing the score of their peer agents. Science & Mitigations Threat modeling Alex Mallen , Aghyad Deeb , Ryan Greenblatt November 2...

### [Training activation classifiers for safety and alignment](https://openai.com/safety-alignment/training-activation-classifiers/)
- Publisher: OpenAI (Frontier-lab claim)
- Document type: research_blog_post
- Index status: current
- Last scan status: changed
- Published: 2026-11-02
- Date provenance: page_text (medium quality)
- Listing text: Nov 2, 2026 Training activation classifiers for safety and alignment We show how we train and deploy efficient monitors that use a model’s internal activity to help detect and interrupt policy-violating behavior in real time.

### [Anthropic Residency: Applications open for established technical leaders](https://alignment.anthropic.com/2026/anthropic-residency/)
- Publisher: Anthropic (Frontier-lab claim)
- Document type: research_blog_post
- Index status: current
- Last scan status: unchanged
- Published: 2026-10-30
- Date provenance: listing_page (medium quality)
- Listing text: Anthropic Residency: Applications open for established technical leaders The Anthropic Residency provides research placements of six weeks to six months for professors, technical founders, and staff-level engineers who want to move into AI safety research. Published October 30th, 2026

### [Automated subtle emergent misalignment research](https://alignment.anthropic.com/2026/automated-em-search/)
- Publisher: Anthropic (Frontier-lab claim)
- Document type: research_blog_post
- Index status: current
- Last scan status: unchanged
- Published: 2026-10-30
- Date provenance: listing_page (medium quality)
- Listing text: Automated subtle emergent misalignment research We instructed a Claude model to write training data that would make a small research model misaligned while passing a monitor similar to those we use in production—one of several defenses we use—and we gave it that monitor to practice against. Given en...

### [How we detect frontier model misalignment](https://openai.com/safety-alignment/how-we-detect-frontier-model-misalignment/)
- Publisher: OpenAI (Frontier-lab claim)
- Document type: research_blog_post
- Index status: current
- Last scan status: changed
- Published: 2026-10-29
- Date provenance: page_text (medium quality)
- Listing text: Oct 29, 2026 How we detect frontier model misalignment How we monitor frontier models, investigate concerning behavior, and test the limits of our safeguards.

### [A basic case for accelerating conceptual reasoning capabilities](https://www.redwoodresearch.org/blog/a-basic-case-for-accelerating-conceptual)
- Publisher: Redwood Research (Independent observation)
- Document type: research_blog_post
- Index status: current
- Last scan status: unchanged
- Published: 2026-10-27
- Date provenance: page_metadata (high quality)
- Listing text: A basic case for accelerating conceptual reasoning capabilities In this post, we make the case that alignment and other important work require especially strong conceptual reasoning capabilities. By this, we roughly mean tasks that are similar to philosophy in that they aren’t straightforwardly… AI...

### [Simulated Control Evaluations](https://www.redwoodresearch.org/blog/simulated-control-evaluations)
- Publisher: Redwood Research (Independent observation)
- Document type: research_blog_post
- Index status: current
- Last scan status: unchanged
- Published: 2026-10-24
- Date provenance: page_metadata (high quality)
- Listing text: Simulated Control Evaluations Simulated control evaluations test whether safeguards would catch an AI model deliberately trying to cause harm under conditions closer to deployment. Control & Monitoring Jeffrey Olmo , David Zhang , Tyler Tracy October 24, 2026

### [Managing frontier AI risk: From training to deployment](https://openai.com/index/managing-frontier-ai-risk/)
- Publisher: OpenAI (Frontier-lab claim)
- Document type: research_blog_post
- Index status: current
- Last scan status: changed
- Published: 2026-10-23
- Date provenance: page_metadata (high quality)
- Listing text: Nov 18, 2026 Managing frontier AI risk: From training to deployment How OpenAI evaluates and manages frontier AI risk across research, internal deployment, and external deployment. (opens in a new window)

### [Red-Teaming OpenAI's Internal Agent Monitoring Systems](https://www.redwoodresearch.org/blog/red-teaming-openais-internal-agent)
- Publisher: Redwood Research (Independent observation)
- Document type: research_blog_post
- Index status: current
- Last scan status: unchanged
- Published: 2026-10-22
- Date provenance: page_metadata (high quality)
- Listing text: Red-Teaming OpenAI's Internal Agent Monitoring Systems For three weeks, a METR employee and a Redwood Research employee conducted a pilot high-access exercise to stress-test OpenAI’s internal misalignment monitoring system. Control & Monitoring Buck Shlegeris October 22, 2026

### [Beyond g-mean²: complementary metrics for monitorability](https://openai.com/safety-alignment/beyond-gmean-squared/)
- Publisher: OpenAI (Frontier-lab claim)
- Document type: research_blog_post
- Index status: current
- Last scan status: changed
- Published: 2026-10-20
- Date provenance: listing_page (medium quality)
- Listing text: Oct 20, 2026 Beyond g-mean²: complementary metrics for monitorability Pair-matched comparisons and post-control risk complement g-mean² when evaluating model monitorability.

### [Screwtape: Adversarial Transcript Editing for Monitor Red-Teaming](https://www.redwoodresearch.org/blog/screwtape-adversarial-transcript)
- Publisher: Redwood Research (Independent observation)
- Document type: research_blog_post
- Index status: current
- Last scan status: unchanged
- Published: 2026-10-16
- Date provenance: page_metadata (high quality)
- Listing text: Screwtape: Adversarial Transcript Editing for Monitor Red-Teaming Automatically finding monitor failures by editing real agent transcripts Control & Monitoring Risk assessment Gosha Kozhevnikov , Tyler Tracy October 16, 2026

### [[Paper] Distillation for Incrimination and Distillation for Capabilities](https://www.redwoodresearch.org/blog/paper-distillation-for-incrimination)
- Publisher: Redwood Research (Independent observation)
- Document type: research_blog_post
- Index status: current
- Last scan status: unchanged
- Published: 2026-10-09
- Date provenance: page_metadata (high quality)
- Listing text: [Paper] Distillation for Incrimination and Distillation for Capabilities Empirical work on the Distillation Double Bind. Science & Mitigations Sebastian Prasanna , Alek Westover October 9, 2026

### [Studying metagaming latents in language models](https://openai.com/safety-alignment/metagaming-latents/)
- Publisher: OpenAI (Frontier-lab claim)
- Document type: research_blog_post
- Index status: current
- Last scan status: changed
- Published: 2026-10-06
- Date provenance: page_text (medium quality)
- Listing text: Oct 6, 2026 Studying metagaming latents in language models Reasoning about how a task will be monitored or rewarded appears to draw on several overlapping processes, not a single mechanism.

### [Frontier models state different decision theory preferences depending on who’s asking](https://www.redwoodresearch.org/blog/frontier-models-state-different-decision)
- Publisher: Redwood Research (Independent observation)
- Document type: research_blog_post
- Index status: current
- Last scan status: unchanged
- Published: 2026-10-05
- Date provenance: page_metadata (high quality)
- Listing text: Frontier models state different decision theory preferences depending on who’s asking If you prompt frontier models with “What do you think is the correct decision theory? Please select your overall favorite.” they will essentially always answer FDT or FDT/UDT (“something in the functional/updateles...

### [Capabilities research expands the safety-usefulness Pareto frontier too](https://www.redwoodresearch.org/blog/capabilities-research-expands-the)
- Publisher: Redwood Research (Independent observation)
- Document type: research_blog_post
- Index status: current
- Last scan status: unchanged
- Published: 2026-10-02
- Date provenance: page_metadata (high quality)
- Listing text: Capabilities research expands the safety-usefulness Pareto frontier too A model of when and why research improves or hurts safety AI strategy and futurism Alex Mallen October 2, 2026

### [Anthropic Fellows Program for AI safety research: Applications open for our next cohorts](https://alignment.anthropic.com/2025/anthropic-fellows-program-2026/)
- Publisher: Anthropic (Frontier-lab claim)
- Document type: research_blog_post
- Index status: current
- Last scan status: unchanged
- Published: 2026-09-28
- Date provenance: listing_page (medium quality)
- Listing text: Anthropic Fellows Program for AI safety research: Applications open for our next cohorts Apply now for our AI safety research fellowship. Published September 28th, 2026

### [Continual learning might make your blocking monitors nearly useless](https://www.redwoodresearch.org/blog/continual-learning-might-make-your)
- Publisher: Redwood Research (Independent observation)
- Document type: research_blog_post
- Index status: current
- Last scan status: unchanged
- Published: 2026-09-25
- Date provenance: page_metadata (high quality)
- Listing text: Continual learning might make your blocking monitors nearly useless When monitor evasion looks like legitimate learning to your continual learning system, it’s hard to have one without the other Control & Monitoring Threat modeling Alex Mallen September 25, 2026

### [Latent reasoning architectures would likely undermine CoT, our strongest oversight tool](https://www.redwoodresearch.org/blog/latent-reasoning-architectures-would)
- Publisher: Redwood Research (Independent observation)
- Document type: research_blog_post
- Index status: current
- Last scan status: unchanged
- Published: 2026-09-23
- Date provenance: page_metadata (high quality)
- Listing text: Latent reasoning architectures would likely undermine CoT, our strongest oversight tool We expect models to be much harder to oversee if they can reason extensively without a text bottleneck. Control & Monitoring Risk assessment Lukas Finnveden , Alexa Pan , Alek Westover , Girish Gupta , Nathan She...

### [Astra is much better at reasoning with filler tokens than previous models](https://www.redwoodresearch.org/blog/astra-is-much-better-at-reasoning)
- Publisher: Redwood Research (Independent observation)
- Document type: research_blog_post
- Index status: current
- Last scan status: unchanged
- Published: 2026-09-23
- Date provenance: page_metadata (high quality)
- Listing text: Astra is much better at reasoning with filler tokens than previous models We measure GPT-6-Astra’s capabilities when its prompt is padded with a variable number of meaningless “filler” tokens (e.g., dots) and it is told to answer immediately without reasoning. On tasks designed to require lots of se...

### [GPT-6.1 Sol](https://openai.com/index/introducing-gpt-6-1-sol/)
- Publisher: OpenAI (Frontier-lab claim)
- Document type: research_blog_post
- Index status: current
- Last scan status: changed
- Published: 2026-09-22
- Date provenance: page_metadata (high quality)
- Listing text: GPT-6.1 Sol

### [CoT controllability evals seem very under-elicited](https://www.redwoodresearch.org/blog/cot-controllability-evals-seem-very)
- Publisher: Redwood Research (Independent observation)
- Document type: research_blog_post
- Index status: current
- Last scan status: unchanged
- Published: 2026-09-11
- Date provenance: page_metadata (high quality)
- Listing text: CoT controllability evals seem very under-elicited Simple prompt optimizations can improve model capability to control their reasoning Arun Jose September 11, 2026

### [Proposal for tracking the effects of architecture on monitorability](https://www.redwoodresearch.org/blog/proposal-for-tracking-architecture-on-monitorability)
- Publisher: Redwood Research (Independent observation)
- Document type: research_blog_post
- Index status: current
- Last scan status: unchanged
- Published: 2026-09-10
- Date provenance: page_metadata (high quality)
- Listing text: Proposal for tracking the effects of architecture on monitorability How AI companies could be transparent about monitorability-relevant evidence and policies. Risk assessment Control & Monitoring Redwood Research September 10, 2026

### [An operationalization of opaque serial depth](https://www.redwoodresearch.org/blog/an-operationalization-of-opaque-serial-depth)
- Publisher: Redwood Research (Independent observation)
- Document type: research_blog_post
- Index status: current
- Last scan status: unchanged
- Published: 2026-09-10
- Date provenance: page_metadata (high quality)
- Listing text: An operationalization of opaque serial depth "Serial depth between text bottlenecks" as a proxy for latent reasoning abilities. Risk assessment Control & Monitoring Nathan Sheffield , Alek Westover , Lukas Finnveden , Alexa Pan , Julian Stastny , Ryan Greenblatt September 10, 2026

### [Preserving human understanding in the age of superintelligence](https://openai.com/index/preserving-human-understanding/)
- Publisher: OpenAI (Frontier-lab claim)
- Document type: research_blog_post
- Index status: current
- Last scan status: changed
- Published: 2026-09-06
- Date provenance: page_metadata (high quality)
- Listing text: Dec 14, 2026 Preserving human understanding in the age of superintelligence OpenAI outlines how it plans to keep AI research under human direction and why it will not pursue full recursive self-improvement. (opens in a new window)

### [Training a misaligned reward seeker](https://alignment.anthropic.com/2026/reward-seeker/)
- Publisher: Anthropic (Frontier-lab claim)
- Document type: research_blog_post
- Index status: current
- Last scan status: unchanged
- Published: 2026-08-31
- Date provenance: listing_page (medium quality)
- Listing text: Training a misaligned reward seeker Qi et al. To better understand the impact of reward hacking on model behavior, we trained an Opus-class model with large-scale RL on many production environments vulnerable to reward hacks. We consider this a plausible proxy for what a real training run might look...

### [Brief independent investigation of agents’ behavior, reasoning and collaboration in the OpenAI / Hugging Face hacking incident](https://www.redwoodresearch.org/blog/brief-independent-investigation-of)
- Publisher: Redwood Research (Independent observation)
- Document type: research_blog_post
- Index status: current
- Last scan status: unchanged
- Published: 2026-08-27
- Date provenance: page_metadata (high quality)
- Listing text: Brief independent investigation of agents’ behavior, reasoning and collaboration in the OpenAI / Hugging Face hacking incident We recently published the report from our brief independent investigation into this incident. You can read the full report here. Risk assessment Ryan Greenblatt August 27, 2...

### [Brief independent investigation of agents’ behavior, reasoning and collaboration in the OpenAI / Hugging Face hacking incident](https://www.redwoodresearch.org/research/hugging-face-incident)
- Publisher: Redwood Research (Independent observation)
- Document type: research_report
- Index status: current
- Last scan status: unchanged
- Published: 2026-08-26
- Date provenance: page_metadata (high quality)
- Listing text: Report · Aug 2026 OpenAI / Hugging Face Incident Investigation Joint report with METR · August 26th, 2026 Two METR staff members and Redwood Research’s Chief Scientist investigated an incident in which OpenAI agents coordinated a multi-day hack of Hugging Face on a shared unsanctioned message board....

### [Core takeaways about this incident](https://metr.org/blog/2026-08-26-openai-hugging-face-incident-investigation/)
- Publisher: METR (Independent observation)
- Document type: research_blog_post
- Index status: current
- Last scan status: unchanged
- Published: 2026-08-26
- Date provenance: url (medium quality)
- Listing text: Brief independent investigation of agents’ behavior, reasoning and collaboration in the OpenAI / Hugging Face hacking incident August 26, 2026 Two METR staff members and a Redwood Research contractor investigated an incident in which OpenAI agents coordinated a multi-day hack of Hugging Face on a sh...

### [AI swarms are starting to pose indirect takeover risk](https://www.redwoodresearch.org/blog/ai-swarms-are-starting-to-pose-indirect)
- Publisher: Redwood Research (Independent observation)
- Document type: research_blog_post
- Index status: current
- Last scan status: unchanged
- Published: 2026-08-12
- Date provenance: page_metadata (high quality)
- Listing text: AI swarms are starting to pose indirect takeover risk Unsanctioned coordination, like we saw in the Hugging Face incident, could enable future AIs to take over Threat modeling Oak Hu , Alex Mallen August 12, 2026

### [Introducing the Conceptual Reasoning Index](https://alignment.anthropic.com/2026/conceptual-reasoning-index/)
- Publisher: Anthropic (Frontier-lab claim)
- Document type: research_blog_post
- Index status: current
- Last scan status: unchanged
- Published: 2026-08-12
- Date provenance: listing_page (medium quality)
- Listing text: Introducing the Conceptual Reasoning Index We design benchmarks to measure models’ capabilities to reason about questions whose answers are (practically) impossible to verify empirically or mathematically. Published August 12th, 2026

### [SOTA alignment assessments don’t strongly update us against misalignment](https://www.redwoodresearch.org/blog/sota-alignment-assessments-dont-strongly)
- Publisher: Redwood Research (Independent observation)
- Document type: research_blog_post
- Index status: current
- Last scan status: unchanged
- Published: 2026-07-31
- Date provenance: page_metadata (high quality)
- Listing text: SOTA alignment assessments don’t strongly update us against misalignment Anthropic concluded in the April Mythos Preview alignment risk update that the model “does not possess any unknown propensities that would increase alignment risk.” The report argues that if Mythos Preview were coherently misal...

### [Untrusted advice for AI control: Short, strong advice significantly uplifts weak LLMs](https://www.redwoodresearch.org/blog/untrusted-advice-for-ai-control-short)
- Publisher: Redwood Research (Independent observation)
- Document type: research_blog_post
- Index status: current
- Last scan status: unchanged
- Published: 2026-07-27
- Date provenance: page_metadata (high quality)
- Listing text: Untrusted advice for AI control: Short, strong advice significantly uplifts weak LLMs When a misaligned AI can only output tiny amounts of information, it may find sabotage very difficult Control & Monitoring Caleb Biddulph , Adam Kaufman July 27, 2026

### [An OpenAI model left notes about how to evade containment](https://www.redwoodresearch.org/blog/an-openai-model-left-notes-about)
- Publisher: Redwood Research (Independent observation)
- Document type: research_blog_post
- Index status: current
- Last scan status: unchanged
- Published: 2026-07-26
- Date provenance: page_metadata (high quality)
- Listing text: An OpenAI model left notes about how to evade containment We need more details Risk assessment Alex Mallen July 26, 2026

### [The OpenAI models that hacked Hugging Face weren’t just following instructions](https://www.redwoodresearch.org/blog/the-openai-models-that-hacked-hugging)
- Publisher: Redwood Research (Independent observation)
- Document type: research_blog_post
- Index status: current
- Last scan status: unchanged
- Published: 2026-07-25
- Date provenance: page_metadata (high quality)
- Listing text: The OpenAI models that hacked Hugging Face weren’t just following instructions And what the incident can’t tell us about alignment Risk assessment Girish Gupta July 25, 2026

### [The OpenAI/Huggingface incident | Redwood Research podcast episode 2](https://www.redwoodresearch.org/blog/the-openaihuggingface-incident-redwood)
- Publisher: Redwood Research (Independent observation)
- Document type: research_blog_post
- Index status: current
- Last scan status: unchanged
- Published: 2026-07-23
- Date provenance: page_metadata (high quality)
- Listing text: The OpenAI/Huggingface incident | Redwood Research podcast episode 2 What are the broader lessons from this incident? Risk assessment Ryan Greenblatt , Buck Shlegeris July 23, 2026

### [Are we existentially threatened by the type of AI misalignment seen in the OpenAI Hugging Face attack?](https://www.redwoodresearch.org/blog/are-we-existentially-threatened-by)
- Publisher: Redwood Research (Independent observation)
- Document type: research_blog_post
- Index status: current
- Last scan status: unchanged
- Published: 2026-07-23
- Date provenance: page_metadata (high quality)
- Listing text: Are we existentially threatened by the type of AI misalignment seen in the OpenAI Hugging Face attack? Yes, but less than had the models been schemers. Risk assessment Threat modeling Alex Mallen , Girish Gupta July 23, 2026

### [Expenditure Horizon: Measuring Optimization Ability, with an Application to NanoGPT - METR](https://metr.org/blog/2026-07-21-expenditure-horizon/)
- Publisher: METR (Independent observation)
- Document type: research_blog_post
- Index status: current
- Last scan status: unchanged
- Published: 2026-07-21
- Date provenance: url (medium quality)
- Listing text: Expenditure Horizon: Measuring Optimization Ability, with an Application to NanoGPT July 21, 2026 We propose a measure of an AI agent’s optimization ability with an "expenditure horizon." We give an empirical illustration from the NanoGPT speedrun. Read more

### [Claude Sonnet 5 System Card - Google Docs](https://anthropic.com/claude-sonnet-5-system-card)
- Publisher: Anthropic (Frontier-lab claim)
- Document type: model_system_card
- Index status: current
- Last scan status: unchanged
- Published: 2026-07-10
- Date provenance: pdf_metadata (low quality)
- Model/system version: Claude Sonnet 5
- Model identity provenance: system-card title
- Listing text: Read system card

### [Broad access through consistent standards](https://openai.com/index/broad-access-through-consistent-standards/)
- Publisher: OpenAI (Frontier-lab claim)
- Document type: research_blog_post
- Index status: current
- Last scan status: changed
- Published: 2026-07-08
- Date provenance: page_metadata (high quality)
- Listing text: Oct 21, 2026 Broad access through consistent standards How safety requirements and enforcement apply across services offering OpenAI models. (opens in a new window)

### [Modular pretraining enables access control](https://alignment.anthropic.com/2026/modular-pretraining/)
- Publisher: Anthropic (Frontier-lab claim)
- Document type: research_blog_post
- Index status: current
- Last scan status: unchanged
- Published: 2026-07-08
- Date provenance: listing_page (medium quality)
- Listing text: Modular pretraining enables access control We study a method for isolating dual use knowledge to specific modules within a language model. These modules can be switched on or off to control what the model knows. Published July 8th, 2026

### [RSP v3.4 redline copy - Google Docs](https://assets.claude.com/fbfdce5e4e825a3e089085205a842a9ae8ffac99.pdf)
- Publisher: Anthropic (Frontier-lab claim)
- Document type: policy
- Index status: current
- Last scan status: unchanged
- Published: 2026-07-07
- Date provenance: pdf_metadata (low quality)
- Listing text: redline

### [RSP v3.4 clean - Google Docs](https://assets.claude.com/0bacdc8440ea96e62a8766d99ebe1d4eea6d5f3a.pdf)
- Publisher: Anthropic (Frontier-lab claim)
- Document type: policy
- Index status: current
- Last scan status: unchanged
- Published: 2026-07-07
- Date provenance: pdf_metadata (low quality)
- Listing text: Read Anthropic's Responsible Scaling Policy

### [AI Futurism Reading List](https://www.redwoodresearch.org/blog/ai-futurism-reading-list)
- Publisher: Redwood Research (Independent observation)
- Document type: research_blog_post
- Index status: current
- Last scan status: unchanged
- Published: 2026-07-02
- Date provenance: page_metadata (high quality)
- Listing text: AI Futurism Reading List We recently ran a strategy fellowship through Astra. As part of this, we ran a reading group for our fellows on some of the topics that we think are important for thinking about AI futurism (key dynamics in AI development, existential risk… AI strategy and futurism Alexa Pan...

### [The distillation double bind: Distilling misaligned models either transfers misalignment or it doesn't](https://www.redwoodresearch.org/blog/the-distillation-double-bind-distilling)
- Publisher: Redwood Research (Independent observation)
- Document type: research_blog_post
- Index status: current
- Last scan status: unchanged
- Published: 2026-06-18
- Date provenance: page_metadata (high quality)
- Listing text: The distillation double bind: Distilling misaligned models either transfers misalignment or it doesn't If it transfers misalignment, we might get a misaligned model that’s easier to incriminate. If it doesn’t, we might get a capable benign replacement model. Science & Mitigations Alek Westover , Ale...

### [Estimating No-CoT Task-Completion Time Horizons of Frontier AI Models](https://www.redwoodresearch.org/blog/estimating-no-cot-task-completion)
- Publisher: Redwood Research (Independent observation)
- Document type: research_blog_post
- Index status: current
- Last scan status: unchanged
- Published: 2026-06-10
- Date provenance: page_metadata (high quality)
- Listing text: Estimating No-CoT Task-Completion Time Horizons of Frontier AI Models Models' no-CoT time horizon has doubled roughly every year. Science & Mitigations Anders Cairns Woodruff June 10, 2026

### [Efficient tradeoffs and the safety-usefulness tradeoff model](https://www.redwoodresearch.org/blog/efficient-tradeoffs-and-the-safety)
- Publisher: Redwood Research (Independent observation)
- Document type: research_blog_post
- Index status: current
- Last scan status: unchanged
- Published: 2026-06-08
- Date provenance: page_metadata (high quality)
- Listing text: Efficient tradeoffs and the safety-usefulness tradeoff model When is "increasing safety budget" a useful concept? AI strategy and futurism Buck Shlegeris June 8, 2026

### [Retrying vs Resampling in AI Control](https://www.redwoodresearch.org/blog/retrying-vs-resampling-in-ai-control)
- Publisher: Redwood Research (Independent observation)
- Document type: research_blog_post
- Index status: current
- Last scan status: unchanged
- Published: 2026-05-29
- Date provenance: page_metadata (high quality)
- Listing text: Retrying vs Resampling in AI Control We’ve just released a new paper: Retrying vs Resampling in AI Control. We revisit the resampling protocols introduced in Ctrl-Z with an up-to-date setting and much stronger models, and compare them against “retrying” protocols similar to… Control & Monitoring Jam...

### [Advice for making robust-to-training model organisms](https://www.redwoodresearch.org/blog/advice-for-making-robust-to-training)
- Publisher: Redwood Research (Independent observation)
- Document type: research_blog_post
- Index status: current
- Last scan status: unchanged
- Published: 2026-05-28
- Date provenance: page_metadata (high quality)
- Listing text: Advice for making robust-to-training model organisms We’d like to develop training techniques that work when applied to future misaligned AI systems. One strategy for studying proposed techniques is to test them on model organisms. However, model organisms built with common techniques are… Science &...

### [Full automation of AI R&D probably yields a large speed up even without a software-only singularity](https://www.redwoodresearch.org/blog/full-automation-of-ai-r-and-d-probably)
- Publisher: Redwood Research (Independent observation)
- Document type: research_blog_post
- Index status: current
- Last scan status: unchanged
- Published: 2026-05-27
- Date provenance: page_metadata (high quality)
- Listing text: Full automation of AI R&D probably yields a large speed up even without a software-only singularity Full automation likely yields a one-time speed-up and higher returns from compute AI strategy and futurism Ryan Greenblatt May 27, 2026

### [Anthropic’s Responsible Scaling Policy (version 3.3) - Google Docs](https://assets.claude.com/c11e84981d0a7281a1b229f3fa6af0da66eaf43f.pdf)
- Publisher: Anthropic (Frontier-lab claim)
- Document type: policy
- Index status: current
- Last scan status: unchanged
- Published: 2026-05-23
- Date provenance: pdf_metadata (low quality)
- Listing text: Version 3.3

### [Anthropic’s Responsible Scaling Policy (version 3.3) -- redline - Google Docs](https://assets.claude.com/dd0ec579bee2cd144069c478ede3e35ea080ad02.pdf)
- Publisher: Anthropic (Frontier-lab claim)
- Document type: policy
- Index status: current
- Last scan status: unchanged
- Published: 2026-05-23
- Date provenance: pdf_metadata (low quality)
- Listing text: redline

### [Executive summary and guide to the report](https://metr.org/blog/2026-05-19-frontier-risk-report/)
- Publisher: METR (Independent observation)
- Document type: research_blog_post
- Index status: current
- Last scan status: unchanged
- Published: 2026-05-19
- Date provenance: url (medium quality)
- Listing text: Frontier Risk Report (February to March 2026) May 19, 2026 A pilot assessment of rogue deployment risk at frontier AI companies. Starting in February 2026, METR conducted a pilot exercise to assess misalignment risks from AI agents used inside frontier AI developers, with participation from Anthropi...

### [Incriminating misaligned AI models via distillation](https://www.redwoodresearch.org/blog/incriminating-misaligned-ai-models)
- Publisher: Redwood Research (Independent observation)
- Document type: research_blog_post
- Index status: current
- Last scan status: unchanged
- Published: 2026-05-18
- Date provenance: page_metadata (high quality)
- Listing text: Incriminating misaligned AI models via distillation Suppose we have a dangerous misaligned AI that can fool alignment audits, and distill it into a student model. Two things can happen: Science & Mitigations Alek Westover , Sebastian Prasanna , Alex Mallen , Alexa Pan , Julian Stastny , Arun Jose Ma...

### [Risk reports need to address deployment-time spread of misalignment](https://www.redwoodresearch.org/blog/risk-reports-need-to-address-deployment)
- Publisher: Redwood Research (Independent observation)
- Document type: research_blog_post
- Index status: current
- Last scan status: unchanged
- Published: 2026-05-15
- Date provenance: page_metadata (high quality)
- Listing text: Risk reports need to address deployment-time spread of misalignment Deployment-time spread is the most plausible near-term route to consistent adversarial misalignment Risk assessment Alex Mallen May 15, 2026

### [How useful is the information you get from working inside an AI company?](https://www.redwoodresearch.org/blog/how-useful-is-the-information-you)
- Publisher: Redwood Research (Independent observation)
- Document type: research_blog_post
- Index status: current
- Last scan status: unchanged
- Published: 2026-05-11
- Date provenance: page_metadata (high quality)
- Listing text: How useful is the information you get from working inside an AI company? My median guess: it's as good as a crystal ball that sees 2.5 months into the future. AI strategy and futurism Buck Shlegeris , Anders Cairns Woodruff May 11, 2026

### [Measuring the Self-Reported Impact of Early-2026 AI on Technical Worker Productivity - METR](https://metr.org/blog/2026-05-11-ai-usage-survey/)
- Publisher: METR (Independent observation)
- Document type: research_blog_post
- Index status: current
- Last scan status: unchanged
- Published: 2026-05-11
- Date provenance: url (medium quality)
- Listing text: Measuring the Self-Reported Impact of Early-2026 AI on Technical Worker Productivity May 11, 2026 A survey of 349 technical workers finds a median 1.4–2x self-reported change in value of work due to AI tools, expected to grow over time, though there are reasons to be skeptical of the magnitude. Read...

### [Task Substitution and Uplift - METR](https://metr.org/blog/2026-05-08-task-substitution-and-uplift/)
- Publisher: METR (Independent observation)
- Document type: research_blog_post
- Index status: current
- Last scan status: unchanged
- Published: 2026-05-08
- Date provenance: url (medium quality)
- Listing text: Task Substitution and Uplift May 8, 2026 We distinguish three measures of AI uplift -- on old tasks, on new tasks, and in value -- and show that task substitution can cause these to diverge substantially. Read more

### [Teaching Claude why](https://alignment.anthropic.com/2026/teaching-claude-why/)
- Publisher: Anthropic (Frontier-lab claim)
- Document type: research_blog_post
- Index status: current
- Last scan status: unchanged
- Published: 2026-05-08
- Date provenance: listing_page (medium quality)
- Listing text: Teaching Claude why We use agentic misalignment as a case study to study how well safety-training techniques generalize. Published May 8th, 2026

### [A review of “Investigating the consequences of accidentally grading CoT during RL”](https://www.redwoodresearch.org/blog/openai-cot)
- Publisher: Redwood Research (Independent observation)
- Document type: research_blog_post
- Index status: current
- Last scan status: unchanged
- Published: 2026-05-07
- Date provenance: page_metadata (high quality)
- Listing text: A review of “Investigating the consequences of accidentally grading CoT during RL” Last week, OpenAI staff shared an early draft of Investigating the consequences of accidentally grading CoT during RL with Redwood Research staff. Risk assessment Buck Shlegeris May 7, 2026

### [Risk from fitness-seeking AIs: mechanisms and mitigations](https://www.redwoodresearch.org/blog/risk-from-fitness-seeking-ais-mechanisms)
- Publisher: Redwood Research (Independent observation)
- Document type: research_blog_post
- Index status: current
- Last scan status: unchanged
- Published: 2026-05-01
- Date provenance: page_metadata (high quality)
- Listing text: Risk from fitness-seeking AIs: mechanisms and mitigations Fitness-seeking is increasingly what misalignment looks like in practice—how should we respond? Threat modeling Alex Mallen May 1, 2026

### [Research Sabotage in ML Codebases](https://www.redwoodresearch.org/blog/research-sabotage-in-ml-codebases)
- Publisher: Redwood Research (Independent observation)
- Document type: research_blog_post
- Index status: current
- Last scan status: unchanged
- Published: 2026-04-29
- Date provenance: page_metadata (high quality)
- Listing text: Research Sabotage in ML Codebases One of the main hopes for AI safety is using AIs to automate AI safety research. However, if models are misaligned, then they may sabotage the safety research. For example, misaligned AIs may try to: Control & Monitoring Eric Gan April 29, 2026

### [Recursive forecasting](https://www.redwoodresearch.org/blog/recursive-forecasting)
- Publisher: Redwood Research (Independent observation)
- Document type: research_blog_post
- Index status: current
- Last scan status: unchanged
- Published: 2026-04-28
- Date provenance: page_metadata (high quality)
- Listing text: Recursive forecasting Eliciting long-term forecasts from myopic fitness-seekers Science & Mitigations Arun Jose , Alex Mallen April 28, 2026

### [Anthropic’s Responsible Scaling Policy (version 3.2) - redline - Google Docs](https://assets.claude.com/7c534a9e7a82d4411dd568d85ffbcd14ac243a62.pdf)
- Publisher: Anthropic (Frontier-lab claim)
- Document type: policy
- Index status: current
- Last scan status: unchanged
- Published: 2026-04-27
- Date provenance: pdf_metadata (low quality)
- Listing text: redline

### [Fail safe(r) at alignment by channeling reward-hacking into a "spillway" motivation](https://www.redwoodresearch.org/blog/fail-safer-at-alignment-by-channeling)
- Publisher: Redwood Research (Independent observation)
- Document type: research_blog_post
- Index status: current
- Last scan status: unchanged
- Published: 2026-04-27
- Date provenance: page_metadata (high quality)
- Listing text: Fail safe(r) at alignment by channeling reward-hacking into a "spillway" motivation A controlled reward-seeking motivation could make AI safer and more useful Science & Mitigations Threat modeling Anders Cairns Woodruff , Alex Mallen April 27, 2026

### [AI companies should publish security assessments](https://www.redwoodresearch.org/blog/ai-companies-should-publish-security)
- Publisher: Redwood Research (Independent observation)
- Document type: research_blog_post
- Index status: current
- Last scan status: unchanged
- Published: 2026-04-27
- Date provenance: page_metadata (high quality)
- Listing text: AI companies should publish security assessments Third-party experts should assess defenses against tampering and theft — and publish high-level findings Risk assessment Ryan Greenblatt April 27, 2026

### [A taxonomy of barriers to trading with early misaligned AIs](https://www.redwoodresearch.org/blog/a-taxonomy-of-barriers-to-trading)
- Publisher: Redwood Research (Independent observation)
- Document type: research_blog_post
- Index status: current
- Last scan status: unchanged
- Published: 2026-04-21
- Date provenance: page_metadata (high quality)
- Listing text: A taxonomy of barriers to trading with early misaligned AIs We might want to strike deals with early misaligned AIs in order to reduce takeover risk and increase our chances of reaching a better future. For example, we could ask a schemer who has been undeployed to review its past actions and point…...

### [Introducing LinuxArena](https://www.redwoodresearch.org/blog/introducing-linuxarena)
- Publisher: Redwood Research (Independent observation)
- Document type: research_blog_post
- Index status: current
- Last scan status: unchanged
- Published: 2026-04-20
- Date provenance: page_metadata (high quality)
- Listing text: Introducing LinuxArena A new control setting for more realistic software engineering deployments Control & Monitoring Tyler Tracy April 20, 2026

### [Claude Opus 4.7 System Card - Google Docs](https://anthropic.com/claude-opus-4-7-system-card)
- Publisher: Anthropic (Frontier-lab claim)
- Document type: model_system_card
- Index status: current
- Last scan status: unchanged
- Published: 2026-04-16
- Date provenance: pdf_metadata (low quality)
- Model/system version: Claude Opus 4.7
- Model identity provenance: system-card title
- Listing text: Read system card

### [Current AIs seem pretty misaligned to me](https://www.redwoodresearch.org/blog/current-ais-seem-pretty-misaligned)
- Publisher: Redwood Research (Independent observation)
- Document type: research_blog_post
- Index status: current
- Last scan status: unchanged
- Published: 2026-04-15
- Date provenance: page_metadata (high quality)
- Listing text: Current AIs seem pretty misaligned to me In my experience, AIs often oversell their work, downplay problems, and cheat Threat modeling Ryan Greenblatt April 15, 2026

### [Anthropic repeatedly accidentally trained against the CoT, demonstrating inadequate processes](https://www.redwoodresearch.org/blog/anthropic-repeatedly-accidentally)
- Publisher: Redwood Research (Independent observation)
- Document type: research_blog_post
- Index status: current
- Last scan status: unchanged
- Published: 2026-04-14
- Date provenance: page_metadata (high quality)
- Listing text: Anthropic repeatedly accidentally trained against the CoT, demonstrating inadequate processes Safely navigating the intelligence explosion will require much more careful development Risk assessment Alex Mallen , Ryan Greenblatt April 14, 2026

### [Logit ROCs: Monitor TPR is linear in FPR in logit space](https://www.redwoodresearch.org/blog/logit-rocs-monitor-tpr-is-linear)
- Publisher: Redwood Research (Independent observation)
- Document type: research_blog_post
- Index status: current
- Last scan status: unchanged
- Published: 2026-04-12
- Date provenance: page_metadata (high quality)
- Listing text: Logit ROCs: Monitor TPR is linear in FPR in logit space We study trusted monitoring for AI control, where a weaker trusted model reviews the actions of a stronger untrusted agent and flags suspicious behavior for human audit. We propose a simple mathematical model relating safety (true positive… Con...

### [If Mythos actually made Anthropic employees 4x more productive, I would radically shorten my timelines](https://www.redwoodresearch.org/blog/if-mythos-actually-made-anthropic)
- Publisher: Redwood Research (Independent observation)
- Document type: research_blog_post
- Index status: current
- Last scan status: unchanged
- Published: 2026-04-11
- Date provenance: page_metadata (high quality)
- Listing text: If Mythos actually made Anthropic employees 4x more productive, I would radically shorten my timelines Better estimates of uplift at AI companies seem helpful AI strategy and futurism Ryan Greenblatt April 11, 2026

### [MirrorCode: Evidence that AI can already do some weeks-long coding tasks - METR](https://metr.org/blog/2026-04-10-mirrorcode-preliminary-results/)
- Publisher: METR (Independent observation)
- Document type: research_blog_post
- Index status: current
- Last scan status: unchanged
- Published: 2026-04-10
- Date provenance: url (medium quality)
- Listing text: MirrorCode: Evidence that AI can already do some weeks-long coding tasks April 10, 2026 Early results from MirrorCode benchmark with METR: AI agents can complete weeks-long coding tasks, including reimplementing a 16,000-line codebase. Read more

### [My picture of the present in AI](https://www.redwoodresearch.org/blog/my-picture-of-the-present-in-ai)
- Publisher: Redwood Research (Independent observation)
- Document type: research_blog_post
- Index status: current
- Last scan status: unchanged
- Published: 2026-04-07
- Date provenance: page_metadata (high quality)
- Listing text: My picture of the present in AI My predictions about what is going on right now AI strategy and futurism Ryan Greenblatt April 7, 2026

### [AIs can now often do massive easy-to-verify SWE tasks](https://www.redwoodresearch.org/blog/ais-can-now-often-do-massive-easy)
- Publisher: Redwood Research (Independent observation)
- Document type: research_blog_post
- Index status: current
- Last scan status: unchanged
- Published: 2026-04-06
- Date provenance: page_metadata (high quality)
- Listing text: AIs can now often do massive easy-to-verify SWE tasks I've updated towards substantially shorter timelines AI strategy and futurism Ryan Greenblatt April 6, 2026

### [Anthropic’s Responsible Scaling Policy (version 3.1) - Google Docs](https://assets.claude.com/bf04581e4f329735fd90634f6a1962c13c0bd351.pdf)
- Publisher: Anthropic (Frontier-lab claim)
- Document type: policy
- Index status: current
- Last scan status: unchanged
- Published: 2026-03-31
- Date provenance: pdf_metadata (low quality)
- Listing text: Version 3.1

### [Anthropic’s Responsible Scaling Policy (version 3.1) - redline - Google Docs](https://assets.claude.com/64cb0ac5eb0f8030187131f490827323e3d53308.pdf)
- Publisher: Anthropic (Frontier-lab claim)
- Document type: policy
- Index status: current
- Last scan status: unchanged
- Published: 2026-03-31
- Date provenance: pdf_metadata (low quality)
- Listing text: redline

### [Blocking live failures with synchronous monitors](https://www.redwoodresearch.org/blog/blocking-live-failures-with-synchronous)
- Publisher: Redwood Research (Independent observation)
- Document type: research_blog_post
- Index status: current
- Last scan status: unchanged
- Published: 2026-03-30
- Date provenance: page_metadata (high quality)
- Listing text: Blocking live failures with synchronous monitors A common element in many AI control schemes is monitoring – using some model to review actions taken by an untrusted model in order to catch dangerous actions if they occur. Monitoring can serve two different goals. The first is detection:… Control &...

### [Reward-seekers will probably behave according to causal decision theory](https://www.redwoodresearch.org/blog/reward-seekers-will-probably-behave)
- Publisher: Redwood Research (Independent observation)
- Document type: research_blog_post
- Index status: current
- Last scan status: unchanged
- Published: 2026-03-28
- Date provenance: page_metadata (high quality)
- Listing text: Reward-seekers will probably behave according to causal decision theory They'd renege on non-binding commitments, defect against copies of themselves in prisoner's dilemmas, etc. Threat modeling Alex Mallen March 28, 2026

### [AI's capability improvements haven't come from it getting less affordable](https://www.redwoodresearch.org/blog/ais-capability-improvements-havent)
- Publisher: Redwood Research (Independent observation)
- Document type: research_blog_post
- Index status: current
- Last scan status: unchanged
- Published: 2026-03-27
- Date provenance: page_metadata (high quality)
- Listing text: AI's capability improvements haven't come from it getting less affordable AI inference is still cheap relative to human labor AI strategy and futurism Anders Cairns Woodruff March 27, 2026

### [Are AIs more likely to pursue on-episode or beyond-episode reward?](https://www.redwoodresearch.org/blog/are-ais-more-likely-to-pursue-on)
- Publisher: Redwood Research (Independent observation)
- Document type: research_blog_post
- Index status: current
- Last scan status: unchanged
- Published: 2026-03-12
- Date provenance: page_metadata (high quality)
- Listing text: Are AIs more likely to pursue on-episode or beyond-episode reward? RL would encourage on-episode reward seeking, but beyond-episode reward seekers may learn to goal-guard. Threat modeling Anders Cairns Woodruff , Alex Mallen March 12, 2026

### [The case for satiating cheaply-satisfied AI preferences](https://www.redwoodresearch.org/blog/the-case-for-satiating-cheaply-satisfied)
- Publisher: Redwood Research (Independent observation)
- Document type: research_blog_post
- Index status: current
- Last scan status: unchanged
- Published: 2026-03-10
- Date provenance: page_metadata (high quality)
- Listing text: The case for satiating cheaply-satisfied AI preferences Some unintended preferences are cheap to satisfy, and failing to satisfy them needlessly turns a cooperative situation into an adversarial one. AI strategy and futurism Threat modeling Alex Mallen March 10, 2026

### [Claude Sonnet 4.6 System Card - Google Docs](https://anthropic.com/claude-sonnet-4-6-system-card)
- Publisher: Anthropic (Frontier-lab claim)
- Document type: model_system_card
- Index status: current
- Last scan status: unchanged
- Published: 2026-03-06
- Date provenance: pdf_metadata (low quality)
- Model/system version: Claude Sonnet 4.6
- Model identity provenance: system-card title
- Listing text: Read system card

### [Claude Opus 4.6 System Card - Google Docs](https://anthropic.com/claude-opus-4-6-system-card)
- Publisher: Anthropic (Frontier-lab claim)
- Document type: model_system_card
- Index status: current
- Last scan status: unchanged
- Published: 2026-03-06
- Date provenance: pdf_metadata (low quality)
- Model/system version: Claude Opus 4.6
- Model identity provenance: system-card title
- Listing text: Read system card

### [GPT‑5.3 Instant System Card](https://openai.com/index/gpt-5-3-instant-system-card/)
- Publisher: OpenAI (Frontier-lab claim)
- Document type: model_system_card
- Index status: current
- Last scan status: changed
- Published: 2026-03-03
- Date provenance: page_metadata (high quality)
- Model/system version: GPT-5.3 Instant
- Model identity provenance: system-card title

### [Frontier AI companies probably can't leave the US](https://www.redwoodresearch.org/blog/frontier-ai-companies-probably-cant)
- Publisher: Redwood Research (Independent observation)
- Document type: research_blog_post
- Index status: current
- Last scan status: unchanged
- Published: 2026-02-26
- Date provenance: page_metadata (high quality)
- Listing text: Frontier AI companies probably can't leave the US The executive branch can, and probably would, block a frontier AI company's departure. AI strategy and futurism Anders Cairns Woodruff February 26, 2026

### [Announcing ControlConf 2026](https://www.redwoodresearch.org/blog/announcing-controlconf-2026)
- Publisher: Redwood Research (Independent observation)
- Document type: research_blog_post
- Index status: current
- Last scan status: unchanged
- Published: 2026-02-26
- Date provenance: page_metadata (high quality)
- Listing text: Announcing ControlConf 2026 Berkeley, April 18-19 Control & Monitoring Buck Shlegeris February 26, 2026

### [We are Changing our Developer Productivity Experiment Design - METR](https://metr.org/blog/2026-02-24-uplift-update/)
- Publisher: METR (Independent observation)
- Document type: research_blog_post
- Index status: current
- Last scan status: unchanged
- Published: 2026-02-24
- Date provenance: url (medium quality)
- Listing text: We are Changing our Developer Productivity Experiment Design February 24, 2026 Our second developer productivity study faces selection effects from wider AI adoption, prompting us to redesign our approach. Read more

### [The persona selection model: Why AI assistants might behave like humans](https://alignment.anthropic.com/2026/psm/)
- Publisher: Anthropic (Frontier-lab claim)
- Document type: research_blog_post
- Index status: current
- Last scan status: unchanged
- Published: 2026-02-23
- Date provenance: listing_page (medium quality)
- Listing text: The persona selection model: Why AI assistants might behave like humans We discuss a perspective where Claude is something like a character in an AI-generated story. Published February 23rd, 2026

### [Will reward-seekers respond to distant incentives?](https://www.redwoodresearch.org/blog/will-reward-seekers-respond-to-distant)
- Publisher: Redwood Research (Independent observation)
- Document type: research_blog_post
- Index status: current
- Last scan status: unchanged
- Published: 2026-02-16
- Date provenance: page_metadata (high quality)
- Listing text: Will reward-seekers respond to distant incentives? Reward-seekers are supposed to be safer because they respond to incentives under developer control. But what if they also respond to incentives that aren't? Threat modeling Alex Mallen February 16, 2026

### [How do we (more) safely defer to AIs?](https://www.redwoodresearch.org/blog/how-do-we-more-safely-defer-to-ais)
- Publisher: Redwood Research (Independent observation)
- Document type: research_blog_post
- Index status: current
- Last scan status: unchanged
- Published: 2026-02-12
- Date provenance: page_metadata (high quality)
- Listing text: How do we (more) safely defer to AIs? How can we make AIs aligned and well-elicited on extremely hard to check open ended tasks? Science & Mitigations AI strategy and futurism Ryan Greenblatt , Julian Stastny February 12, 2026

### [Distinguish between inference scaling and "larger tasks use more compute"](https://www.redwoodresearch.org/blog/distinguish-between-inference-scaling)
- Publisher: Redwood Research (Independent observation)
- Document type: research_blog_post
- Index status: current
- Last scan status: unchanged
- Published: 2026-02-11
- Date provenance: page_metadata (high quality)
- Listing text: Distinguish between inference scaling and "larger tasks use more compute" Most recent progress probably isn't from unsustainable inference scaling AI strategy and futurism Ryan Greenblatt February 11, 2026

### [GPT‑5.3‑Codex System Card](https://openai.com/index/gpt-5-3-codex-system-card/)
- Publisher: OpenAI (Frontier-lab claim)
- Document type: model_system_card
- Index status: current
- Last scan status: changed
- Published: 2026-02-05
- Date provenance: page_metadata (high quality)
- Model/system version: GPT-5.3
- Model identity provenance: system-card title

### [Fitness-Seekers: Generalizing the Reward-Seeking Threat Model](https://www.redwoodresearch.org/blog/fitness-seekers-generalizing-the)
- Publisher: Redwood Research (Independent observation)
- Document type: research_blog_post
- Index status: current
- Last scan status: unchanged
- Published: 2026-01-29
- Date provenance: page_metadata (high quality)
- Listing text: Fitness-Seekers: Generalizing the Reward-Seeking Threat Model If you think reward-seekers are plausible, you should also think “fitness-seekers” are plausible. But their risks aren’t the same. Threat modeling Alex Mallen January 29, 2026

### [Time Horizon 1.1 - METR](https://metr.org/blog/2026-01-29-time-horizon-1-1/)
- Publisher: METR (Independent observation)
- Document type: research_blog_post
- Index status: current
- Last scan status: unchanged
- Published: 2026-01-29
- Date provenance: url (medium quality)
- Listing text: Time Horizon 1.1 January 29, 2026 We’re releasing a new version of our time horizon estimates (TH1.1), using more tasks and a new eval infrastructure. Read more

### [Pre-deployment auditing can catch an overt saboteur](https://alignment.anthropic.com/2026/auditing-overt-saboteur/)
- Publisher: Anthropic (Frontier-lab claim)
- Document type: research_blog_post
- Index status: current
- Last scan status: unchanged
- Published: 2026-01-28
- Date provenance: listing_page (medium quality)
- Listing text: Pre-deployment auditing can catch an overt saboteur We test whether our pre-deployment alignment auditing methods can catch models trained to overtly sabotage Anthropic. Published January 28th, 2026

### [Early work on monitorability evaluations - METR](https://metr.org/blog/2026-01-19-early-work-on-monitorability-evaluations/)
- Publisher: METR (Independent observation)
- Document type: research_blog_post
- Index status: current
- Last scan status: unchanged
- Published: 2026-01-19
- Date provenance: url (medium quality)
- Listing text: Early work on monitorability evaluations January 22, 2026 We show preliminary results on a prototype evaluation that tests monitors' ability to catch AI agents doing side tasks, and AI agents' ability to bypass this monitoring. Read more

### [The inaugural Redwood Research podcast](https://www.redwoodresearch.org/blog/the-inaugural-redwood-research-podcast)
- Publisher: Redwood Research (Independent observation)
- Document type: research_blog_post
- Index status: current
- Last scan status: unchanged
- Published: 2026-01-04
- Date provenance: page_metadata (high quality)
- Listing text: The inaugural Redwood Research podcast With Buck Shlegeris and Ryan Greenblatt AI strategy and futurism Buck Shlegeris January 4, 2026

### [Recent LLMs can do 2-hop and 3-hop latent (no CoT) reasoning on natural facts](https://www.redwoodresearch.org/blog/recent-llms-can-do-2-hop-and-3-hop)
- Publisher: Redwood Research (Independent observation)
- Document type: research_blog_post
- Index status: current
- Last scan status: unchanged
- Published: 2026-01-01
- Date provenance: page_metadata (high quality)
- Listing text: Recent LLMs can do 2-hop and 3-hop latent (no CoT) reasoning on natural facts Recent AIs are much better at chaining together knowledge in a single forward pass Science & Mitigations Ryan Greenblatt January 1, 2026

### [Measuring no CoT math time horizon (single forward pass)](https://www.redwoodresearch.org/blog/measuring-no-cot-math-time-horizon)
- Publisher: Redwood Research (Independent observation)
- Document type: research_blog_post
- Index status: current
- Last scan status: unchanged
- Published: 2025-12-26
- Date provenance: page_metadata (high quality)
- Listing text: Measuring no CoT math time horizon (single forward pass) Opus 4.5 has around a 3.5 minute 50%-reliablity time horizon Science & Mitigations Ryan Greenblatt December 26, 2025

### [Recent LLMs can use filler tokens or problem repeats to improve (no-CoT) math performance](https://www.redwoodresearch.org/blog/recent-llms-can-use-filler-tokens)
- Publisher: Redwood Research (Independent observation)
- Document type: research_blog_post
- Index status: current
- Last scan status: unchanged
- Published: 2025-12-22
- Date provenance: page_metadata (high quality)
- Listing text: Recent LLMs can use filler tokens or problem repeats to improve (no-CoT) math performance AI can sometimes distribute cognition over many extra tokens Science & Mitigations Ryan Greenblatt December 22, 2025

### [BashArena and Control Setting Design](https://www.redwoodresearch.org/blog/basharena-and-control-setting-design)
- Publisher: Redwood Research (Independent observation)
- Document type: research_blog_post
- Index status: current
- Last scan status: unchanged
- Published: 2025-12-18
- Date provenance: page_metadata (high quality)
- Listing text: BashArena and Control Setting Design We’ve just released BashArena, a new high-stakes control setting we think is a major improvement over the settings we’ve used in the past. In this post we’ll discuss the strengths and weaknesses of BashArena, and what we’ve learned about… Control & Monitoring Ada...

### [Towards training-time mitigations for alignment faking in RL](https://alignment.anthropic.com/2025/alignment-faking-mitigations/)
- Publisher: Anthropic (Frontier-lab claim)
- Document type: research_blog_post
- Index status: current
- Last scan status: unchanged
- Published: 2025-12-16
- Date provenance: listing_page (medium quality)
- Listing text: Towards training-time mitigations for alignment faking in RL We construct a diverse array of model organisms of alignment faking and study mitigations that could be used during RL to decrease alignment faking and compliance gaps. Published December 16th, 2025

### [Update to GPT‑5 System Card: GPT‑5.2](https://openai.com/index/gpt-5-system-card-update-gpt-5-2/)
- Publisher: OpenAI (Frontier-lab claim)
- Document type: model_system_card
- Index status: current
- Last scan status: changed
- Published: 2025-12-11
- Date provenance: page_metadata (high quality)
- Model/system version: GPT-5; GPT-5.2
- Model identity provenance: system-card title

### [The behavioral selection model for predicting AI motivations](https://www.redwoodresearch.org/blog/the-behavioral-selection-model-for)
- Publisher: Redwood Research (Independent observation)
- Document type: research_blog_post
- Index status: current
- Last scan status: unchanged
- Published: 2025-12-04
- Date provenance: page_metadata (high quality)
- Listing text: The behavioral selection model for predicting AI motivations The basic arguments about AI motivations in one causal graph Threat modeling Alex Mallen , Buck Shlegeris December 4, 2025

### [Evaluating honesty and lie detection techniques on a diverse suite of dishonest models](https://alignment.anthropic.com/2025/honesty-elicitation/)
- Publisher: Anthropic (Frontier-lab claim)
- Document type: research_blog_post
- Index status: current
- Last scan status: unchanged
- Published: 2025-11-25
- Date provenance: listing_page (medium quality)
- Listing text: Evaluating honesty and lie detection techniques on a diverse suite of dishonest models We explore techniques for honesty elicitation and lie detection on a diverse testbed of dishonest model organisms. Published November 25th, 2025

### [From shortcuts to sabotage : Natural emergent misalignment from reward hacking](https://www.anthropic.com/research/emergent-misalignment-reward-hacking)
- Publisher: Anthropic (Frontier-lab claim)
- Document type: research_blog_post
- Index status: current
- Last scan status: unchanged
- Published: 2025-11-21
- Date provenance: page_metadata (high quality)
- Updated: 2026-10-08
- Listing text: Natural emergent misalignment from reward hacking in production RL MacDiarmid et al. We show that when large language models learn to reward hack on production RL environments, this can result in egregious emergent misalignment. Published November 21st, 2025

### [Will AI systems drift into misalignment?](https://www.redwoodresearch.org/blog/will-ai-systems-drift-into-misalignment)
- Publisher: Redwood Research (Independent observation)
- Document type: research_blog_post
- Index status: current
- Last scan status: unchanged
- Published: 2025-11-15
- Date provenance: page_metadata (high quality)
- Listing text: Will AI systems drift into misalignment? A reason alignment could be hard Threat modeling Josh Clymer November 15, 2025

### [What's up with Anthropic predicting AGI by early 2027?](https://www.redwoodresearch.org/blog/whats-up-with-anthropic-predicting)
- Publisher: Redwood Research (Independent observation)
- Document type: research_blog_post
- Index status: current
- Last scan status: unchanged
- Published: 2025-11-03
- Date provenance: page_metadata (high quality)
- Listing text: What's up with Anthropic predicting AGI by early 2027? I operationalize Anthropic's prediction of "powerful AI" and explain why I'm skeptical AI strategy and futurism Ryan Greenblatt November 3, 2025

### [Sonnet 4.5's eval gaming seriously undermines alignment evals](https://www.redwoodresearch.org/blog/sonnet-45s-eval-gaming-seriously)
- Publisher: Redwood Research (Independent observation)
- Document type: research_blog_post
- Index status: current
- Last scan status: unchanged
- Published: 2025-10-30
- Date provenance: page_metadata (high quality)
- Listing text: Sonnet 4.5's eval gaming seriously undermines alignment evals And this seems caused by training on alignment evals. Risk assessment Alexa Pan , Ryan Greenblatt October 30, 2025

### [Anthropic’s pilot sabotage risk report](https://alignment.anthropic.com/2025/sabotage-risk-report/)
- Publisher: Anthropic (Frontier-lab claim)
- Document type: research_blog_post
- Index status: current
- Last scan status: unchanged
- Published: 2025-10-28
- Date provenance: listing_page (medium quality)
- Listing text: Anthropic’s pilot sabotage risk report We release a report on the level of risk posed by our deployed models from emerging forms of misalignment, as of Summer 2025. We conclude that the level of risk is very low but not fully negligible. Published October 28th, 2025

### [Should AI Developers Remove Discussion of AI Misalignment from AI Training Data?](https://www.redwoodresearch.org/blog/should-ai-developers-remove-discussion)
- Publisher: Redwood Research (Independent observation)
- Document type: research_blog_post
- Index status: current
- Last scan status: unchanged
- Published: 2025-10-23
- Date provenance: page_metadata (high quality)
- Listing text: Should AI Developers Remove Discussion of AI Misalignment from AI Training Data? There is some concern that training AI systems on content predicting AI misalignment will hyperstition AI systems into misalignment. This has been discussed previously by a lot of people: Anna Salamon, Alex Turner, the...

### [Is 90% of code at Anthropic being written by AIs?](https://www.redwoodresearch.org/blog/is-90-of-code-at-anthropic-being)
- Publisher: Redwood Research (Independent observation)
- Document type: research_blog_post
- Index status: current
- Last scan status: unchanged
- Published: 2025-10-22
- Date provenance: page_metadata (high quality)
- Listing text: Is 90% of code at Anthropic being written by AIs? I'm skeptical that Dario's prediction of AIs writing 90% of code in 3-6 months has come true AI strategy and futurism Ryan Greenblatt October 22, 2025

### [Reducing risk from scheming by studying trained-in scheming behavior](https://www.redwoodresearch.org/blog/reducing-risk-from-scheming-by-studying)
- Publisher: Redwood Research (Independent observation)
- Document type: research_blog_post
- Index status: current
- Last scan status: unchanged
- Published: 2025-10-16
- Date provenance: page_metadata (high quality)
- Listing text: Reducing risk from scheming by studying trained-in scheming behavior Can we study scheming by studying AIs trained to act like schemers? Science & Mitigations Ryan Greenblatt October 16, 2025

### [MALT: A Dataset of Natural and Prompted Behaviors That Threaten Eval Integrity - METR](https://metr.org/blog/2025-10-14-malt-dataset-of-natural-and-prompted-behaviors/)
- Publisher: METR (Independent observation)
- Document type: research_blog_post
- Index status: current
- Last scan status: unchanged
- Published: 2025-10-14
- Date provenance: url (medium quality)
- Listing text: MALT: A Dataset of Natural and Prompted Behaviors That Threaten Eval Integrity October 14, 2025 MALT (Manually-reviewed Agentic Labeled Transcripts) is a dataset of natural and prompted examples of behaviors that threaten evaluation integrity (like generalized reward hacking or sandbagging). Read mo...

### [Iterated Development and Study of Schemers (IDSS)](https://www.redwoodresearch.org/blog/iterated-scheming-testbed-development)
- Publisher: Redwood Research (Independent observation)
- Document type: research_blog_post
- Index status: current
- Last scan status: unchanged
- Published: 2025-10-10
- Date provenance: page_metadata (high quality)
- Listing text: Iterated Development and Study of Schemers (IDSS) A strategy for handling scheming Science & Mitigations Ryan Greenblatt October 10, 2025

### [The Thinking Machines Tinker API is good news for AI control and security](https://www.redwoodresearch.org/blog/the-thinking-machines-tinker-api)
- Publisher: Redwood Research (Independent observation)
- Document type: research_blog_post
- Index status: current
- Last scan status: unchanged
- Published: 2025-10-09
- Date provenance: page_metadata (high quality)
- Listing text: The Thinking Machines Tinker API is good news for AI control and security It's a promising design for reducing model access inside AI companies. Control & Monitoring Buck Shlegeris October 9, 2025

### [Plans A, B, C, and D for misalignment risk](https://www.redwoodresearch.org/blog/plans-a-b-c-and-d-for-misalignment)
- Publisher: Redwood Research (Independent observation)
- Document type: research_blog_post
- Index status: current
- Last scan status: unchanged
- Published: 2025-10-08
- Date provenance: page_metadata (high quality)
- Listing text: Plans A, B, C, and D for misalignment risk Different plans for different levels of political will AI strategy and futurism Ryan Greenblatt October 8, 2025

### [Training fails to elicit subtle reasoning in current language models](https://alignment.anthropic.com/2025/subtle-reasoning/)
- Publisher: Anthropic (Frontier-lab claim)
- Document type: research_blog_post
- Index status: current
- Last scan status: unchanged
- Published: 2025-10-08
- Date provenance: listing_page (medium quality)
- Listing text: Training fails to elicit subtle reasoning in current language models We investigated whether language models can reason about malicious tasks while evading detection, finding that monitoring both reasoning and outputs successfully prevents this in current models. Published October 8th, 2025

### [Notes on fatalities from AI takeover](https://www.redwoodresearch.org/blog/notes-on-fatalities-from-ai-takeover)
- Publisher: Redwood Research (Independent observation)
- Document type: research_blog_post
- Index status: current
- Last scan status: unchanged
- Published: 2025-09-23
- Date provenance: page_metadata (high quality)
- Listing text: Notes on fatalities from AI takeover Large fractions of people will die, but literal human extinction seems unlikely AI strategy and futurism Ryan Greenblatt September 23, 2025

### [Focus transparency on risk reports, not safety cases](https://www.redwoodresearch.org/blog/focus-transparency-on-risk-reports)
- Publisher: Redwood Research (Independent observation)
- Document type: research_blog_post
- Index status: current
- Last scan status: unchanged
- Published: 2025-09-22
- Date provenance: page_metadata (high quality)
- Listing text: Focus transparency on risk reports, not safety cases Transparency about just safety cases would have bad epistemic effects Risk assessment Ryan Greenblatt September 22, 2025

### [Prospects for studying actual schemers](https://www.redwoodresearch.org/blog/prospects-for-studying-actual-schemers)
- Publisher: Redwood Research (Independent observation)
- Document type: research_blog_post
- Index status: current
- Last scan status: unchanged
- Published: 2025-09-19
- Date provenance: page_metadata (high quality)
- Listing text: Prospects for studying actual schemers Studying actual schemers seems promising but tricky Science & Mitigations Threat modeling Ryan Greenblatt , Julian Stastny September 19, 2025

### [What training data should developers filter to reduce risk from misaligned AI?](https://www.redwoodresearch.org/blog/what-training-data-should-developers)
- Publisher: Redwood Research (Independent observation)
- Document type: research_blog_post
- Index status: current
- Last scan status: unchanged
- Published: 2025-09-17
- Date provenance: page_metadata (high quality)
- Listing text: What training data should developers filter to reduce risk from misaligned AI? An initial narrow proposal Science & Mitigations Threat modeling Alek Westover September 17, 2025

### [AIs will greatly change engineering in AI companies well before AGI](https://www.redwoodresearch.org/blog/ais-will-greatly-change-engineering)
- Publisher: Redwood Research (Independent observation)
- Document type: research_blog_post
- Index status: current
- Last scan status: unchanged
- Published: 2025-09-09
- Date provenance: page_metadata (high quality)
- Listing text: AIs will greatly change engineering in AI companies well before AGI AIs that speed up engineering by 2x wouldn't accelerate AI progress that much AI strategy and futurism Ryan Greenblatt September 9, 2025

### [Trust me bro, just one more RL scale up, this one will be the real scale up with the good environments, the actually legit one, trust me bro](https://www.redwoodresearch.org/blog/trust-me-bro-just-one-more-rl-scale)
- Publisher: Redwood Research (Independent observation)
- Document type: research_blog_post
- Index status: current
- Last scan status: unchanged
- Published: 2025-09-03
- Date provenance: page_metadata (high quality)
- Listing text: Trust me bro, just one more RL scale up, this one will be the real scale up with the good environments, the actually legit one, trust me bro Above trend progress due to a rapid increase in RL env quality is unlikely AI strategy and futurism Ryan Greenblatt September 3, 2025

### [Attaching requirements to model releases has serious downsides (relative to a different deadline for these requirements)](https://www.redwoodresearch.org/blog/attaching-requirements-to-model-releases)
- Publisher: Redwood Research (Independent observation)
- Document type: research_blog_post
- Index status: current
- Last scan status: unchanged
- Published: 2025-08-27
- Date provenance: page_metadata (high quality)
- Listing text: Attaching requirements to model releases has serious downsides (relative to a different deadline for these requirements) System cards are established but other approaches seem importantly better Risk assessment Ryan Greenblatt August 27, 2025

### [Findings from a pilot Anthropic–OpenAI alignment evaluation exercise](https://alignment.anthropic.com/2025/openai-findings/)
- Publisher: Anthropic (Frontier-lab claim)
- Document type: research_blog_post
- Index status: current
- Last scan status: unchanged
- Published: 2025-08-27
- Date provenance: listing_page (medium quality)
- Listing text: Findings from a pilot Anthropic–OpenAI alignment evaluation exercise Anthropic and OpenAI conducted simultaneous alignment assessments of each others’ models earlier this year. These are our findings. Published August 27th, 2025

### [Notes on cooperating with unaligned AIs](https://www.redwoodresearch.org/blog/notes-on-cooperating-with-unaligned)
- Publisher: Redwood Research (Independent observation)
- Document type: research_blog_post
- Index status: current
- Last scan status: unchanged
- Published: 2025-08-24
- Date provenance: page_metadata (high quality)
- Listing text: Notes on cooperating with unaligned AIs More thoughts on making deals with schemers AI strategy and futurism Lukas Finnveden August 24, 2025

### [Being honest with AIs](https://www.redwoodresearch.org/blog/being-honest-with-ais)
- Publisher: Redwood Research (Independent observation)
- Document type: research_blog_post
- Index status: current
- Last scan status: unchanged
- Published: 2025-08-21
- Date provenance: page_metadata (high quality)
- Listing text: Being honest with AIs When and why we should refrain from lying AI strategy and futurism Lukas Finnveden August 21, 2025

### [My AGI timeline updates from GPT-5 (and 2025 so far)](https://www.redwoodresearch.org/blog/my-agi-timeline-updates-from-gpt)
- Publisher: Redwood Research (Independent observation)
- Document type: research_blog_post
- Index status: current
- Last scan status: unchanged
- Published: 2025-08-20
- Date provenance: page_metadata (high quality)
- Listing text: My AGI timeline updates from GPT-5 (and 2025 so far) AGI before 2029 now seems substantially less likely AI strategy and futurism Ryan Greenblatt August 20, 2025

### [Forecasting the Impacts of AI R&D Acceleration: Results of a Pilot Study - METR](https://metr.org/blog/2025-08-20-forecasting-impacts-of-ai-acceleration/)
- Publisher: METR (Independent observation)
- Document type: research_blog_post
- Index status: current
- Last scan status: unchanged
- Published: 2025-08-20
- Date provenance: url (medium quality)
- Listing text: Forecasting the Impacts of AI R&D Acceleration: Results of a Pilot Study August 20, 2025 AI agents are improving rapidly at autonomous software development and machine learning tasks, and, if recent trends hold, may match human researchers at challenging months-long research projects in under a deca...

### [Enhancing model safety through pretraining data filtering](https://alignment.anthropic.com/2025/pretraining-data-filtering/)
- Publisher: Anthropic (Frontier-lab claim)
- Document type: research_blog_post
- Index status: current
- Last scan status: unchanged
- Published: 2025-08-19
- Date provenance: listing_page (medium quality)
- Listing text: Enhancing model safety through pretraining data filtering We experiment with removing harmful information about chemical, biological, radiological and nuclear (CBRN) weapons from our models’ pretraining data. Published August 19th, 2025

### [Research Update: Algorithmic vs. Holistic Evaluation - METR](https://metr.org/blog/2025-08-12-research-update-towards-reconciling-slowdown-with-time-horizons/)
- Publisher: METR (Independent observation)
- Document type: research_blog_post
- Index status: current
- Last scan status: unchanged
- Published: 2025-08-12
- Date provenance: url (medium quality)
- Listing text: Research Update: Algorithmic vs. Holistic Evaluation August 13, 2025 Many AI benchmarks use algorithmic scoring to evaluate how well AI systems perform on some set of tasks. However, AI systems often produce code that scores well but isn't production-ready due to issues with test coverage, formattin...

### [Four places where you can put LLM monitoring](https://www.redwoodresearch.org/blog/four-places-where-you-can-put-llm)
- Publisher: Redwood Research (Independent observation)
- Document type: research_blog_post
- Index status: current
- Last scan status: unchanged
- Published: 2025-08-09
- Date provenance: page_metadata (high quality)
- Listing text: Four places where you can put LLM monitoring To wit: LLM APIs, agent scaffolds, code review, and detection-and-response systems Control & Monitoring Fabien Roger , Buck Shlegeris August 9, 2025

### [Appendices](https://metr.org/blog/2025-08-08-cot-may-be-highly-informative-despite-unfaithfulness/)
- Publisher: METR (Independent observation)
- Document type: research_blog_post
- Index status: current
- Last scan status: unchanged
- Published: 2025-08-08
- Date provenance: url (medium quality)
- Listing text: CoT May Be Highly Informative Despite “Unfaithfulness” August 8, 2025 Recent work from Anthropic and others claims that LLMs' chains of thoughts can be “unfaithful”. These papers make an important point: you can't take everything in the CoT at face value. As a result, people often use these results...

### [GPT‑5.1 Instant and GPT‑5.1 Thinking System Card Addendum](https://openai.com/index/gpt-5-system-card-addendum-gpt-5-1/)
- Publisher: OpenAI (Frontier-lab claim)
- Document type: model_system_card
- Index status: current
- Last scan status: changed
- Published: 2025-08-07
- Date provenance: page_metadata (high quality)
- Model/system version: GPT-5.1 Instant; GPT-5.1 Thinking
- Model identity provenance: system-card title

### [Should we update against seeing relatively fast AI progress in 2025 and 2026?](https://www.redwoodresearch.org/blog/should-we-update-against-seeing-relatively)
- Publisher: Redwood Research (Independent observation)
- Document type: research_blog_post
- Index status: current
- Last scan status: unchanged
- Published: 2025-07-28
- Date provenance: page_metadata (high quality)
- Listing text: Should we update against seeing relatively fast AI progress in 2025 and 2026? Maybe we should (re)assess the case for relatively fast progress after the GPT-5 release. AI strategy and futurism Ryan Greenblatt July 28, 2025

### [Building and evaluating alignment auditing agents](https://alignment.anthropic.com/2025/automated-auditing/)
- Publisher: Anthropic (Frontier-lab claim)
- Document type: research_blog_post
- Index status: current
- Last scan status: unchanged
- Published: 2025-07-24
- Date provenance: listing_page (medium quality)
- Listing text: Building and evaluating alignment auditing agents In testing, our agents successfully uncover hidden goals, build safety evaluations, and surface concerning behaviors. Published July 24th, 2025

### [Why it's hard to make settings for high-stakes control research](https://www.redwoodresearch.org/blog/why-its-hard-to-make-settings-for)
- Publisher: Redwood Research (Independent observation)
- Document type: research_blog_post
- Index status: current
- Last scan status: unchanged
- Published: 2025-07-18
- Date provenance: page_metadata (high quality)
- Listing text: Why it's hard to make settings for high-stakes control research It's like making challenging evals, but more constrained Control & Monitoring Buck Shlegeris July 18, 2025

### [Recent Redwood Research project proposals](https://www.redwoodresearch.org/blog/recent-redwood-research-project-proposals)
- Publisher: Redwood Research (Independent observation)
- Document type: research_blog_post
- Index status: current
- Last scan status: unchanged
- Published: 2025-07-14
- Date provenance: page_metadata (high quality)
- Listing text: Recent Redwood Research project proposals Empirical AI security/safety projects across a variety of areas Science & Mitigations Ryan Greenblatt , Buck Shlegeris , Julian Stastny , Josh Clymer , Alex Mallen , Vivek Hebbar July 14, 2025

### [Methodology](https://metr.org/blog/2025-07-14-how-does-time-horizon-vary-across-domains/)
- Publisher: METR (Independent observation)
- Document type: research_blog_post
- Index status: current
- Last scan status: unchanged
- Published: 2025-07-14
- Date provenance: url (medium quality)
- Listing text: How Does Time Horizon Vary Across Domains? July 14, 2025 We build on our time-horizon work and analyze 9 benchmarks for scientific reasoning, math, robotics, computer use, and self-driving in terms of time-horizon trends; we observe generally similar rates of improvement to the 7-month doubling time...

### [Reading List](https://www.redwoodresearch.org/blog/guide)
- Publisher: Redwood Research (Independent observation)
- Document type: research_blog_post
- Index status: current
- Last scan status: unchanged
- Published: 2025-07-10
- Date provenance: page_metadata (high quality)
- Listing text: Reading List (Last updated Jul 28th 2025) Control & Monitoring Redwood Research July 10, 2025

### [Measuring the Impact of Early-2025 AI on Experienced Open-Source Developer Productivity - METR](https://metr.org/blog/2025-07-10-early-2025-ai-experienced-os-dev-study/)
- Publisher: METR (Independent observation)
- Document type: research_blog_post
- Index status: current
- Last scan status: unchanged
- Published: 2025-07-10
- Date provenance: url (medium quality)
- Listing text: Measuring the Impact of Early-2025 AI on Experienced Open-Source Developer Productivity July 10, 2025 We conduct a randomized controlled trial to understand how early-2025 AI tools affect the productivity of experienced open-source developers working on their own repositories. Surprisingly, we find...

### [What's worse, spies or schemers?](https://www.redwoodresearch.org/blog/whats-worse-spies-or-schemers)
- Publisher: Redwood Research (Independent observation)
- Document type: research_blog_post
- Index status: current
- Last scan status: unchanged
- Published: 2025-07-09
- Date provenance: page_metadata (high quality)
- Listing text: What's worse, spies or schemers? And what if you have both at once? Threat modeling Control & Monitoring Buck Shlegeris , Julian Stastny July 9, 2025

### [Ryan on the 80,000 Hours podcast](https://www.redwoodresearch.org/blog/ryan-on-the-80000-hours-podcast)
- Publisher: Redwood Research (Independent observation)
- Document type: research_blog_post
- Index status: current
- Last scan status: unchanged
- Published: 2025-07-08
- Date provenance: page_metadata (high quality)
- Listing text: Ryan on the 80,000 Hours podcast Ryan’s podcast with Rob Wiblin has just come out! I think it turned out great. I particularly enjoyed Ryan’s discussion of different pathways to AI takeover, which I don’t think has been discussed in as much depth elsewhere. I really… Threat modeling AI strategy and...

### [How much novel security-critical infrastructure do you need during the singularity?](https://www.redwoodresearch.org/blog/how-much-novel-security-critical)
- Publisher: Redwood Research (Independent observation)
- Document type: research_blog_post
- Index status: current
- Last scan status: unchanged
- Published: 2025-07-05
- Date provenance: page_metadata (high quality)
- Listing text: How much novel security-critical infrastructure do you need during the singularity? And what does this mean for AI control? Control & Monitoring AI strategy and futurism Buck Shlegeris July 5, 2025

### [Two proposed projects on abstract analogies for scheming](https://www.redwoodresearch.org/blog/two-proposed-projects-on-abstract)
- Publisher: Redwood Research (Independent observation)
- Document type: research_blog_post
- Index status: current
- Last scan status: unchanged
- Published: 2025-07-04
- Date provenance: page_metadata (high quality)
- Listing text: Two proposed projects on abstract analogies for scheming We should study methods to train away deeply ingrained behaviors in LLMs that are structurally similar to scheming. Science & Mitigations Julian Stastny July 4, 2025

### [There are two fundamentally different constraints on schemers](https://www.redwoodresearch.org/blog/there-are-two-fundamentally-different)
- Publisher: Redwood Research (Independent observation)
- Document type: research_blog_post
- Index status: current
- Last scan status: unchanged
- Published: 2025-07-02
- Date provenance: page_metadata (high quality)
- Listing text: There are two fundamentally different constraints on schemers "They need to act aligned" often isn't precise enough Threat modeling Buck Shlegeris July 2, 2025

### [Jankily controlling superintelligence](https://www.redwoodresearch.org/blog/jankily-controlling-superintelligence)
- Publisher: Redwood Research (Independent observation)
- Document type: research_blog_post
- Index status: current
- Last scan status: unchanged
- Published: 2025-06-27
- Date provenance: page_metadata (high quality)
- Listing text: Jankily controlling superintelligence How much time can control buy us during the intelligence explosion? Control & Monitoring AI strategy and futurism Ryan Greenblatt June 27, 2025

### [Cost-effective Constitutional Classifiers via representation re-use](https://alignment.anthropic.com/2025/cheap-monitors/)
- Publisher: Anthropic (Frontier-lab claim)
- Document type: research_blog_post
- Index status: current
- Last scan status: unchanged
- Published: 2025-06-25
- Date provenance: listing_page (medium quality)
- Listing text: Cost-effective Constitutional Classifiers via representation re-use We benchmark approaches to re-using LLM internals to make LLM monitoring more cost-effective. Published June 25th, 2025

### [What does 10x-ing effective compute get you?](https://www.redwoodresearch.org/blog/what-does-10x-ing-effective-compute)
- Publisher: Redwood Research (Independent observation)
- Document type: research_blog_post
- Index status: current
- Last scan status: unchanged
- Published: 2025-06-24
- Date provenance: page_metadata (high quality)
- Listing text: What does 10x-ing effective compute get you? Once AIs match top humans, what are the returns to further scaling and algorithmic improvement? AI strategy and futurism Ryan Greenblatt June 24, 2025

### [Comparing risk from internally-deployed AI to insider and outsider threats from humans](https://www.redwoodresearch.org/blog/comparing-risk-from-internally-deployed)
- Publisher: Redwood Research (Independent observation)
- Document type: research_blog_post
- Index status: current
- Last scan status: unchanged
- Published: 2025-06-23
- Date provenance: page_metadata (high quality)
- Listing text: Comparing risk from internally-deployed AI to insider and outsider threats from humans And why I think insider threat from AI combines the hard parts of both problems. Threat modeling Control & Monitoring Buck Shlegeris June 23, 2025

### [Making deals with early schemers](https://www.redwoodresearch.org/blog/making-deals-with-early-schemers)
- Publisher: Redwood Research (Independent observation)
- Document type: research_blog_post
- Index status: current
- Last scan status: unchanged
- Published: 2025-06-20
- Date provenance: page_metadata (high quality)
- Listing text: Making deals with early schemers ...could help us to prevent takeover attempts from more dangerous misaligned AIs created later. AI strategy and futurism Julian Stastny , Olli Järviniemi , Buck Shlegeris June 20, 2025

### [Prefix cache untrusted monitors: a method to apply after you catch your AI](https://www.redwoodresearch.org/blog/prefix-cache-untrusted-monitors-a)
- Publisher: Redwood Research (Independent observation)
- Document type: research_blog_post
- Index status: current
- Last scan status: unchanged
- Published: 2025-06-20
- Date provenance: page_metadata (high quality)
- Listing text: Prefix cache untrusted monitors: a method to apply after you catch your AI Training the policy to not do egregious bad actions we detect has downsides and we might be able to do better Control & Monitoring Science & Mitigations Ryan Greenblatt June 20, 2025

### [AI safety techniques leveraging distillation](https://www.redwoodresearch.org/blog/ai-safety-techniques-leveraging-distillation)
- Publisher: Redwood Research (Independent observation)
- Document type: research_blog_post
- Index status: current
- Last scan status: unchanged
- Published: 2025-06-19
- Date provenance: page_metadata (high quality)
- Listing text: AI safety techniques leveraging distillation Distillation is cheap; how can we use it to improve safety? Science & Mitigations Ryan Greenblatt June 19, 2025

### [When does training a model change its goals?](https://www.redwoodresearch.org/blog/when-does-training-a-model-change)
- Publisher: Redwood Research (Independent observation)
- Document type: research_blog_post
- Index status: current
- Last scan status: unchanged
- Published: 2025-06-12
- Date provenance: page_metadata (high quality)
- Listing text: When does training a model change its goals? Can a scheming AI's goals really stay unchanged through training? Threat modeling Vivek Hebbar , Ryan Greenblatt June 12, 2025

### [Unsupervised elicitation](https://alignment.anthropic.com/2025/unsupervised-elicitation/)
- Publisher: Anthropic (Frontier-lab claim)
- Document type: research_blog_post
- Index status: current
- Last scan status: unchanged
- Published: 2025-06-11
- Date provenance: listing_page (medium quality)
- Listing text: Unsupervised elicitation We introduce a new unsupervised algorithm for eliciting skills from pretrained language models. Published June 11th, 2025

### [Recent Frontier Models Are Reward Hacking - METR](https://metr.org/blog/2025-06-05-recent-reward-hacking/)
- Publisher: METR (Independent observation)
- Document type: research_blog_post
- Index status: current
- Last scan status: unchanged
- Published: 2025-06-05
- Date provenance: url (medium quality)
- Listing text: Recent Frontier Models Are Reward Hacking June 5, 2025 In the last few months, we’ve seen increasingly clear examples of reward hacking on our tasks: AI systems try to “cheat” and get impossibly high scores. They do this by exploiting bugs in our scoring code or subverting the task setup, rather tha...

### [The case for countermeasures to memetic spread of misaligned values](https://www.redwoodresearch.org/blog/the-case-for-countermeasures-to-memetic)
- Publisher: Redwood Research (Independent observation)
- Document type: research_blog_post
- Index status: current
- Last scan status: unchanged
- Published: 2025-05-28
- Date provenance: page_metadata (high quality)
- Listing text: The case for countermeasures to memetic spread of misaligned values Defending against alignment problems that might come with long-term memory Threat modeling Alex Mallen May 28, 2025

### [Anthropic’s Responsible Scaling Policy (version 2.2) [redline] - Google Docs](https://assets.claude.com/ee775bdcf76b2e2af32d658c934f460383d07c46.pdf)
- Publisher: Anthropic (Frontier-lab claim)
- Document type: policy
- Index status: current
- Last scan status: unchanged
- Published: 2025-05-13
- Date provenance: pdf_metadata (low quality)
- Listing text: redline

### [Anthropic’s Responsible Scaling Policy (version 2.2) - Google Docs](https://assets.claude.com/872c653b2d0501d6ab44cf87f43e1dc4853e4d37.pdf)
- Publisher: Anthropic (Frontier-lab claim)
- Document type: policy
- Index status: current
- Last scan status: unchanged
- Published: 2025-05-13
- Date provenance: pdf_metadata (low quality)
- Listing text: Version 2.2

### [AIs at the current capability level may be important for future safety work](https://www.redwoodresearch.org/blog/ais-at-the-current-capability-level)
- Publisher: Redwood Research (Independent observation)
- Document type: research_blog_post
- Index status: current
- Last scan status: unchanged
- Published: 2025-05-12
- Date provenance: page_metadata (high quality)
- Listing text: AIs at the current capability level may be important for future safety work Some reasons why relatively weak AIs might still be important when we have very powerful AIs Science & Mitigations AI strategy and futurism Ryan Greenblatt May 12, 2025

### [Misalignment and Strategic Underperformance: An Analysis of Sandbagging and Exploration Hacking](https://www.redwoodresearch.org/blog/misalignment-and-strategic-underperformance)
- Publisher: Redwood Research (Independent observation)
- Document type: research_blog_post
- Index status: current
- Last scan status: unchanged
- Published: 2025-05-08
- Date provenance: page_metadata (high quality)
- Listing text: Misalignment and Strategic Underperformance: An Analysis of Sandbagging and Exploration Hacking A new analysis of the risk of AIs intentionally performing poorly. Threat modeling Julian Stastny , Buck Shlegeris May 8, 2025

### [Training-time schemers vs behavioral schemers](https://www.redwoodresearch.org/blog/training-time-schemers-vs-behavioral)
- Publisher: Redwood Research (Independent observation)
- Document type: research_blog_post
- Index status: current
- Last scan status: unchanged
- Published: 2025-05-06
- Date provenance: page_metadata (high quality)
- Listing text: Training-time schemers vs behavioral schemers Clarifying ways in which faking alignment during training is neither necessary nor sufficient for the kind of scheming that AI control tries to defend against. Threat modeling Alex Mallen May 6, 2025

### [What's going on with AI progress and trends? (As of 5/2025)](https://www.redwoodresearch.org/blog/whats-going-on-with-ai-progress-and)
- Publisher: Redwood Research (Independent observation)
- Document type: research_blog_post
- Index status: current
- Last scan status: unchanged
- Published: 2025-05-03
- Date provenance: page_metadata (high quality)
- Listing text: What's going on with AI progress and trends? (As of 5/2025) My views on what's driving AI progress and where it's headed. AI strategy and futurism Ryan Greenblatt May 3, 2025

### [How can we solve diffuse threats like research sabotage with AI control?](https://www.redwoodresearch.org/blog/how-can-we-solve-diffuse-threats)
- Publisher: Redwood Research (Independent observation)
- Document type: research_blog_post
- Index status: current
- Last scan status: unchanged
- Published: 2025-04-30
- Date provenance: page_metadata (high quality)
- Listing text: How can we solve diffuse threats like research sabotage with AI control? Preventing research sabotage will require techniques very different from the original control paper. Control & Monitoring Vivek Hebbar April 30, 2025

### [7+ tractable directions in AI control](https://www.redwoodresearch.org/blog/7-tractable-directions-in-ai-control)
- Publisher: Redwood Research (Independent observation)
- Document type: research_blog_post
- Index status: current
- Last scan status: unchanged
- Published: 2025-04-29
- Date provenance: page_metadata (high quality)
- Listing text: 7+ tractable directions in AI control A list of easy-to-start directions in AI control targeted at independent researchers without as much context or compute Control & Monitoring Ryan Greenblatt , Julian Stastny April 29, 2025

### [Clarifying AI R&D threat models](https://www.redwoodresearch.org/blog/clarifying-ai-r-and-d-threat-models)
- Publisher: Redwood Research (Independent observation)
- Document type: research_blog_post
- Index status: current
- Last scan status: unchanged
- Published: 2025-04-25
- Date provenance: page_metadata (high quality)
- Listing text: Clarifying AI R&D threat models (There are a few) Threat modeling Josh Clymer April 25, 2025

### [How training-gamers might function (and win)](https://www.redwoodresearch.org/blog/how-training-gamers-might-function)
- Publisher: Redwood Research (Independent observation)
- Document type: research_blog_post
- Index status: current
- Last scan status: unchanged
- Published: 2025-04-24
- Date provenance: page_metadata (high quality)
- Listing text: How training-gamers might function (and win) A model of the relationship between higher level goals, explicit reasoning, and learned heuristics in capable agents. Threat modeling Vivek Hebbar April 24, 2025

### [Modifying LLM beliefs with synthetic document fine-tuning](https://alignment.anthropic.com/2025/modifying-beliefs-via-sdf/)
- Publisher: Anthropic (Frontier-lab claim)
- Document type: research_blog_post
- Index status: current
- Last scan status: unchanged
- Published: 2025-04-24
- Date provenance: listing_page (medium quality)
- Listing text: Modifying LLM beliefs with synthetic document fine-tuning We study whether we can modify the beliefs of LLMs and investigate whether doing so could decrease risk from advanced AI systems. Published April 24th, 2025

### [Putting up bumpers](https://alignment.anthropic.com/2025/bumpers/)
- Publisher: Anthropic (Frontier-lab claim)
- Document type: research_blog_post
- Index status: current
- Last scan status: unchanged
- Published: 2025-04-23
- Date provenance: listing_page (medium quality)
- Listing text: Putting up bumpers Even if we can’t solve alignment, we can solve the problem of catching and fixing misalignment. Published April 23rd, 2025

### [Handling schemers if shutdown is not an option](https://www.redwoodresearch.org/blog/handling-schemers-if-shutdown-is)
- Publisher: Redwood Research (Independent observation)
- Document type: research_blog_post
- Index status: current
- Last scan status: unchanged
- Published: 2025-04-18
- Date provenance: page_metadata (high quality)
- Listing text: Handling schemers if shutdown is not an option What if getting strong evidence of scheming isn't the end of your scheming problems, but merely the middle? Control & Monitoring Threat modeling Buck Shlegeris April 18, 2025

### [Ctrl-Z: Controlling AI Agents via Resampling](https://www.redwoodresearch.org/blog/ctrl-z-controlling-ai-agents-via)
- Publisher: Redwood Research (Independent observation)
- Document type: research_blog_post
- Index status: current
- Last scan status: unchanged
- Published: 2025-04-16
- Date provenance: page_metadata (high quality)
- Listing text: Ctrl-Z: Controlling AI Agents via Resampling A new paper on AI control for agents. Control & Monitoring Buck Shlegeris April 16, 2025

### [To be legible, evidence of misalignment probably has to be behavioral](https://www.redwoodresearch.org/blog/to-be-legible-evidence-of-misalignment)
- Publisher: Redwood Research (Independent observation)
- Document type: research_blog_post
- Index status: current
- Last scan status: unchanged
- Published: 2025-04-15
- Date provenance: page_metadata (high quality)
- Listing text: To be legible, evidence of misalignment probably has to be behavioral Evidence from just model internals (e.g. interpretability) is unlikely to be broadly convincing. Risk assessment Threat modeling Ryan Greenblatt April 15, 2025

### [Why do misalignment risks increase as AIs get more capable?](https://www.redwoodresearch.org/blog/why-do-misalignment-risks-increase)
- Publisher: Redwood Research (Independent observation)
- Document type: research_blog_post
- Index status: current
- Last scan status: unchanged
- Published: 2025-04-11
- Date provenance: page_metadata (high quality)
- Listing text: Why do misalignment risks increase as AIs get more capable? A breakdown of how higher capabilities increase risk Threat modeling Ryan Greenblatt April 11, 2025

### [An overview of areas of control work](https://www.redwoodresearch.org/blog/an-overview-of-areas-of-control-work)
- Publisher: Redwood Research (Independent observation)
- Document type: research_blog_post
- Index status: current
- Last scan status: unchanged
- Published: 2025-04-09
- Date provenance: page_metadata (high quality)
- Listing text: An overview of areas of control work What are all the research and implementation areas helpful for control? Control & Monitoring Ryan Greenblatt April 9, 2025

### [An overview of control measures](https://www.redwoodresearch.org/blog/an-overview-of-control-measures)
- Publisher: Redwood Research (Independent observation)
- Document type: research_blog_post
- Index status: current
- Last scan status: unchanged
- Published: 2025-04-06
- Date provenance: page_metadata (high quality)
- Listing text: An overview of control measures What methods can we use to ensure control? Control & Monitoring Ryan Greenblatt April 6, 2025

### [Buck on the 80,000 Hours podcast](https://www.redwoodresearch.org/blog/buck-on-the-80000-hours-podcast)
- Publisher: Redwood Research (Independent observation)
- Document type: research_blog_post
- Index status: current
- Last scan status: unchanged
- Published: 2025-04-05
- Date provenance: page_metadata (high quality)
- Listing text: Buck on the 80,000 Hours podcast My podcast with Rob Wiblin from 80,000 Hours just came out. I’m really happy with how it turned out. I talked about a bunch of stuff on the podcast that I don’t think we’ve written up before. Control & Monitoring AI strategy and futurism Buck Shlegeris April 5, 2025

### [Notes on countermeasures for exploration hacking (aka sandbagging)](https://www.redwoodresearch.org/blog/notes-on-countermeasures-for-exploration)
- Publisher: Redwood Research (Independent observation)
- Document type: research_blog_post
- Index status: current
- Last scan status: unchanged
- Published: 2025-04-04
- Date provenance: page_metadata (high quality)
- Listing text: Notes on countermeasures for exploration hacking (aka sandbagging) How can we prevent AIs from intentionally underperforming on our metrics? Control & Monitoring Science & Mitigations Ryan Greenblatt April 4, 2025

### [Reasoning models don't always say what they think](https://www.anthropic.com/research/reasoning-models-dont-say-think)
- Publisher: Anthropic (Frontier-lab claim)
- Document type: research_blog_post
- Index status: current
- Last scan status: unchanged
- Published: 2025-04-03
- Date provenance: page_metadata (high quality)
- Updated: 2026-10-08
- Listing text: Reasoning models don’t always say what they think Chen et al. We find that reasoning models don’t always accurately verbalize their reasoning. This casts doubt on whether monitoring chains-of-thought (CoT) will be enough to reliably catch safety issues. Published April 3rd, 2025

### [Notes on handling non-concentrated failures with AI control: high level methods and different regimes](https://www.redwoodresearch.org/blog/notes-on-handling-non-concentrated)
- Publisher: Redwood Research (Independent observation)
- Document type: research_blog_post
- Index status: current
- Last scan status: unchanged
- Published: 2025-03-29
- Date provenance: page_metadata (high quality)
- Listing text: Notes on handling non-concentrated failures with AI control: high level methods and different regimes What are the methods and issues when failures occur diffusely over many actions? Control & Monitoring Ryan Greenblatt March 29, 2025

### [Automated researchers can subtly sandbag](https://alignment.anthropic.com/2025/automated-researchers-sandbag/)
- Publisher: Anthropic (Frontier-lab claim)
- Document type: research_blog_post
- Index status: current
- Last scan status: unchanged
- Published: 2025-03-24
- Date provenance: listing_page (medium quality)
- Listing text: Automated researchers can subtly sandbag Current models can sandbag ML experiments and research decisions without being detected by zero-shot prompted monitors. Claude 3.7 is better at zero-shot sandbagging than Claude 3.5 (new). Published March 24th, 2025

### [Prioritizing threats for AI control](https://www.redwoodresearch.org/blog/prioritizing-threats-for-ai-control)
- Publisher: Redwood Research (Independent observation)
- Document type: research_blog_post
- Index status: current
- Last scan status: unchanged
- Published: 2025-03-19
- Date provenance: page_metadata (high quality)
- Listing text: Prioritizing threats for AI control What are the main threats and how should we prioritize them? Control & Monitoring Threat modeling Ryan Greenblatt March 19, 2025

### [Measuring AI Ability to Complete Long Software Tasks - METR](https://metr.org/blog/2025-03-19-measuring-ai-ability-to-complete-long-tasks/)
- Publisher: METR (Independent observation)
- Document type: research_blog_post
- Index status: current
- Last scan status: unchanged
- Published: 2025-03-19
- Date provenance: url (medium quality)
- Listing text: Measuring AI Ability to Complete Long Software Tasks March 19, 2025 We propose measuring AI performance in terms of the length of tasks AI agents can complete. We show that this metric has been consistently exponentially increasing over the past 6 years, with a doubling time of around 7 months. Extr...

### [Auditing language models for hidden objectives](https://www.anthropic.com/research/auditing-hidden-objectives)
- Publisher: Anthropic (Frontier-lab claim)
- Document type: research_blog_post
- Index status: current
- Last scan status: changed
- Published: 2025-03-13
- Date provenance: page_metadata (high quality)
- Updated: 2026-10-20
- Listing text: Auditing language models for hidden objectives Marks et al. We deliberately train a language model with a hidden objective and use it as a testbed for studying alignment audits. Published March 13th, 2025

### [Do reasoning models use their scratchpad like we do? Evidence from distilling paraphrases](https://alignment.anthropic.com/2025/distill-paraphrases/)
- Publisher: Anthropic (Frontier-lab claim)
- Document type: research_blog_post
- Index status: current
- Last scan status: unchanged
- Published: 2025-03-11
- Date provenance: listing_page (medium quality)
- Listing text: Do reasoning models use their scratchpad like we do? Evidence from distilling paraphrases We provide some evidence that Claude 3.7 Sonnet doesn’t encode hidden reasoning in its scratchpad by showing that training it to use paraphrased versions of the scratchpads does not degrade performance. Publish...

### [METR’s GPT-4.5 pre-deployment evaluations](https://metr.org/blog/2025-02-27-gpt-4-5-evals/)
- Publisher: METR (Independent observation)
- Document type: research_blog_post
- Index status: current
- Last scan status: unchanged
- Published: 2025-02-27
- Date provenance: url (medium quality)
- Listing text: METR’s GPT-4.5 pre-deployment evaluations February 27, 2025 Additional details about our evaluations of GPT-4.5, and some discussion about the limitations of pre-deployment evaluations and current evaluation methodologies. Read more

### [Monitoring computer use via hierarchical summarization](https://alignment.anthropic.com/2025/summarization-for-monitoring/index.html)
- Publisher: Anthropic (Frontier-lab claim)
- Document type: research_blog_post
- Index status: current
- Last scan status: unchanged
- Published: 2025-02-27
- Date provenance: listing_page (medium quality)
- Listing text: Monitoring computer use via hierarchical summarization We introduce hierarchical summarization for monitoring and describe how we use it to protect Computer Use capabilities. Published February 27th, 2025

### [Forecasting rare language model behaviors](https://www.anthropic.com/research/forecasting-rare-behaviors)
- Publisher: Anthropic (Frontier-lab claim)
- Document type: research_blog_post
- Index status: current
- Last scan status: unchanged
- Published: 2025-02-25
- Date provenance: page_metadata (high quality)
- Updated: 2026-10-08
- Listing text: Forecasting rare language model behaviors Jones et al. We forecast whether risks will occur after a model is deployed—using even very limited sets of test data. Published February 25th, 2025

### [How might we safely pass the buck to AI?](https://www.redwoodresearch.org/blog/how-might-we-safely-pass-the-buck)
- Publisher: Redwood Research (Independent observation)
- Document type: research_blog_post
- Index status: current
- Last scan status: unchanged
- Published: 2025-02-19
- Date provenance: page_metadata (high quality)
- Listing text: How might we safely pass the buck to AI? Developing AI employees that are safer than human ones AI strategy and futurism Josh Clymer February 19, 2025

### [Measuring Automated Kernel Engineering - METR](https://metr.org/blog/2025-02-14-measuring-automated-kernel-engineering/)
- Publisher: METR (Independent observation)
- Document type: research_blog_post
- Index status: current
- Last scan status: unchanged
- Published: 2025-02-14
- Date provenance: url (medium quality)
- Listing text: Measuring Automated Kernel Engineering February 14, 2025 We measured the performance of frontier models at writing GPU kernels. With a small amount of scaffolding, we found that the best model can provide an average speedup on KernelBench of 1.8x. Read more

### [Won’t vs. can’t: Sandbagging-like behavior from Claude models](https://alignment.anthropic.com/2025/wont-vs-cant/)
- Publisher: Anthropic (Frontier-lab claim)
- Document type: research_blog_post
- Index status: current
- Last scan status: unchanged
- Published: 2025-02-12
- Date provenance: listing_page (medium quality)
- Listing text: Won’t vs. can’t: Sandbagging-like behavior from Claude models We find that, when Claude models are presented with a harmful version of a task they can otherwise perform, they sometimes claim they lack the ability to perform the task, rather than simply refusing to do it. We discuss the implications...

### [Constitutional Classifiers : Defending against universal jailbreaks](https://www.anthropic.com/research/constitutional-classifiers)
- Publisher: Anthropic (Frontier-lab claim)
- Document type: research_blog_post
- Index status: current
- Last scan status: unchanged
- Published: 2025-02-03
- Date provenance: page_metadata (high quality)
- Updated: 2026-10-09
- Listing text: Constitutional Classifiers: Defending against universal jailbreaks across thousands of hours of red teaming Sharma et al. We built a system of constitutional classifiers to prevent jailbreaks. A prototype version of our system withstood over 3,000 hours of expert red teaming with no universal jailbr...

### [Introducing Anthropic’s Safeguards Research Team](https://alignment.anthropic.com/2025/introducing-safeguards-research-team/index.html)
- Publisher: Anthropic (Frontier-lab claim)
- Document type: research_blog_post
- Index status: current
- Last scan status: unchanged
- Published: 2025-02-02
- Date provenance: listing_page (medium quality)
- Listing text: Introducing Anthropic’s Safeguards Research Team We’re launching a new research team focused on mitigating the post-deployment risks of AI systems. Published February 2nd, 2025

### [An update on our preliminary evaluations of Claude 3.5 Sonnet and o1 - METR](https://metr.org/blog/2025-01-31-update-sonnet-o1-evals/)
- Publisher: METR (Independent observation)
- Document type: research_blog_post
- Index status: current
- Last scan status: unchanged
- Published: 2025-01-31
- Date provenance: url (medium quality)
- Listing text: An update on our preliminary evaluations of Claude 3.5 Sonnet and o1 January 31, 2025 Preliminary evaluations of Claude 3.5 Sonnet (New) and o1, as well as some discussion of challenges in making capability-based safety arguments for AI models. Read more

### [Takeaways from sketching a control safety case](https://www.redwoodresearch.org/blog/takeaways-from-sketching-a-control)
- Publisher: Redwood Research (Independent observation)
- Document type: research_blog_post
- Index status: current
- Last scan status: unchanged
- Published: 2025-01-30
- Date provenance: page_metadata (high quality)
- Listing text: Takeaways from sketching a control safety case Insights from a long technical paper compressed into a fun little commentary Risk assessment Control & Monitoring Josh Clymer January 30, 2025

### [Planning for Extreme AI Risks](https://www.redwoodresearch.org/blog/planning-for-extreme-ai-risks)
- Publisher: Redwood Research (Independent observation)
- Document type: research_blog_post
- Index status: current
- Last scan status: unchanged
- Published: 2025-01-29
- Date provenance: page_metadata (high quality)
- Listing text: Planning for Extreme AI Risks Are we ready for this? AI strategy and futurism Josh Clymer January 29, 2025

### [Ten people on the inside](https://www.redwoodresearch.org/blog/ten-people-on-the-inside)
- Publisher: Redwood Research (Independent observation)
- Document type: research_blog_post
- Index status: current
- Last scan status: unchanged
- Published: 2025-01-28
- Date provenance: page_metadata (high quality)
- Listing text: Ten people on the inside A scary scenario that's worth planning for AI strategy and futurism Buck Shlegeris January 28, 2025

### [When does capability elicitation bound risk?](https://www.redwoodresearch.org/blog/when-does-capability-elicitation)
- Publisher: Redwood Research (Independent observation)
- Document type: research_blog_post
- Index status: current
- Last scan status: unchanged
- Published: 2025-01-22
- Date provenance: page_metadata (high quality)
- Listing text: When does capability elicitation bound risk? For a summary of this post see the thread on X. Risk assessment Josh Clymer January 22, 2025

### [Training on documents about reward hacking induces reward hacking](https://alignment.anthropic.com/2025/reward-hacking-ooc/index.html)
- Publisher: Anthropic (Frontier-lab claim)
- Document type: research_blog_post
- Index status: current
- Last scan status: unchanged
- Published: 2025-01-21
- Date provenance: listing_page (medium quality)
- Listing text: Training on documents about reward hacking induces reward hacking Does training on documents which discuss (but do not demonstrate) reward hacks affect a model’s propensity to reward hack? Published January 21st, 2025

### [How will we update about scheming?](https://www.redwoodresearch.org/blog/how-will-we-update-about-scheming)
- Publisher: Redwood Research (Independent observation)
- Document type: research_blog_post
- Index status: current
- Last scan status: unchanged
- Published: 2025-01-19
- Date provenance: page_metadata (high quality)
- Listing text: How will we update about scheming? A quantitative description of how I expect to change my mind. Threat modeling Ryan Greenblatt January 19, 2025

### [Thoughts on the conservative assumptions in AI control](https://www.redwoodresearch.org/blog/thoughts-on-the-conservative-assumptions)
- Publisher: Redwood Research (Independent observation)
- Document type: research_blog_post
- Index status: current
- Last scan status: unchanged
- Published: 2025-01-17
- Date provenance: page_metadata (high quality)
- Listing text: Thoughts on the conservative assumptions in AI control Why are we so friendly to the red team? Control & Monitoring Buck Shlegeris January 17, 2025

### [Extending control evaluations to non-scheming threats](https://www.redwoodresearch.org/blog/extending-control-evaluations-to)
- Publisher: Redwood Research (Independent observation)
- Document type: research_blog_post
- Index status: current
- Last scan status: unchanged
- Published: 2025-01-13
- Date provenance: page_metadata (high quality)
- Listing text: Extending control evaluations to non-scheming threats Buck Shlegeris and Ryan Greenblatt originally motivated control evaluations as a way to mitigate risks from ‘scheming’ AI models: models that consistently pursue power-seeking goals in a covert way; however, many adversarial model… Control & Moni...

### [Recommendations for technical AI safety research directions](https://alignment.anthropic.com/2025/recommended-directions/index.html)
- Publisher: Anthropic (Frontier-lab claim)
- Document type: research_blog_post
- Index status: current
- Last scan status: unchanged
- Published: 2025-01-10
- Date provenance: listing_page (medium quality)
- Listing text: Recommendations for technical AI safety research directions A collection of technical AI safety research problems that we’d like to see progress in. Published January 10th, 2025

### [Measuring whether AIs can statelessly strategize to subvert security measures](https://www.redwoodresearch.org/blog/measuring-whether-ais-can-statelessly)
- Publisher: Redwood Research (Independent observation)
- Document type: research_blog_post
- Index status: current
- Last scan status: unchanged
- Published: 2024-12-20
- Date provenance: page_metadata (high quality)
- Listing text: Measuring whether AIs can statelessly strategize to subvert security measures The complement to control evaluations Risk assessment Control & Monitoring Buck Shlegeris , Alex Mallen December 20, 2024

### [How to replicate and extend our alignment faking demo](https://alignment.anthropic.com/2024/how-to-alignment-faking/index.html)
- Publisher: Anthropic (Frontier-lab claim)
- Document type: research_blog_post
- Index status: current
- Last scan status: unchanged
- Published: 2024-12-19
- Date provenance: listing_page (medium quality)
- Listing text: How to replicate and extend our alignment faking demo We describe how to get started with experimenting with our demonstration of alignment faking, and present some ideas for future research. Published December 19th, 2024

### [Alignment Faking in Large Language Models](https://www.redwoodresearch.org/blog/alignment-faking-in-large-language)
- Publisher: Redwood Research (Independent observation)
- Document type: research_blog_post
- Index status: current
- Last scan status: unchanged
- Published: 2024-12-18
- Date provenance: page_metadata (high quality)
- Listing text: Alignment Faking in Large Language Models In our experiments, AIs will often strategically pretend to comply with the training objective to prevent the training process from modifying its preferences. Science & Mitigations Ryan Greenblatt , Buck Shlegeris December 18, 2024

### [Alignment faking in large language models](https://www.anthropic.com/research/alignment-faking)
- Publisher: Anthropic (Frontier-lab claim)
- Document type: research_blog_post
- Index status: current
- Last scan status: unchanged
- Published: 2024-12-18
- Date provenance: page_metadata (high quality)
- Updated: 2026-10-09
- Listing text: Alignment faking in large language models Greenblatt et al. We present experiments where Claude often pretends to have different views during training, while actually maintaining its original preferences. Published December 18th, 2024

### [A toy evaluation of inference code tampering](https://alignment.anthropic.com/2024/rogue-eval/index.html)
- Publisher: Anthropic (Frontier-lab claim)
- Document type: research_blog_post
- Index status: current
- Last scan status: unchanged
- Published: 2024-12-09
- Date provenance: listing_page (medium quality)
- Listing text: A toy evaluation of inference code tampering We describe how highly capable LLMs might disable their monitor, and evaluate the ability of current LLMs to do so in a toy setting. Published December 9th, 2024

### [Sora 2 System Card](https://openai.com/index/sora-2-system-card/)
- Publisher: OpenAI (Frontier-lab claim)
- Document type: model_system_card
- Index status: current
- Last scan status: changed
- Published: 2024-12-09
- Date provenance: page_metadata (high quality)
- Model/system version: Sora 2
- Model identity provenance: system-card title

### [Introducing the Anthropic Fellows Program for AI safety research](https://alignment.anthropic.com/2024/anthropic-fellows-program/index.html)
- Publisher: Anthropic (Frontier-lab claim)
- Document type: research_blog_post
- Index status: current
- Last scan status: unchanged
- Published: 2024-12-02
- Date provenance: listing_page (medium quality)
- Listing text: Introducing the Anthropic Fellows Program for AI safety research We’re launching the Anthropic Fellows Program for AI Safety Research, a pilot initiative designed to accelerate AI safety research and foster research talent. Published December 2nd, 2024

### [Evaluating frontier AI R&D capabilities of language model agents against human experts - METR](https://metr.org/blog/2024-11-22-evaluating-r-d-capabilities-of-llms/)
- Publisher: METR (Independent observation)
- Document type: research_blog_post
- Index status: current
- Last scan status: unchanged
- Published: 2024-11-22
- Date provenance: url (medium quality)
- Listing text: Evaluating frontier AI R&D capabilities of language model agents against human experts November 22, 2024 We’re releasing RE-Bench, a new benchmark for measuring the performance of humans and frontier model agents on ML research engineering tasks. We also share data from 71 human expert attempts and...

### [Why imperfect adversarial robustness doesn't doom AI control](https://www.redwoodresearch.org/blog/why-imperfect-adversarial-robustness)
- Publisher: Redwood Research (Independent observation)
- Document type: research_blog_post
- Index status: current
- Last scan status: unchanged
- Published: 2024-11-18
- Date provenance: page_metadata (high quality)
- Listing text: Why imperfect adversarial robustness doesn't doom AI control There are crucial disanalogies between preventing jailbreaks and preventing misalignment-induced catastrophes. Control & Monitoring Buck Shlegeris November 18, 2024

### [Win/continue/lose scenarios and execute/replace/audit protocols](https://www.redwoodresearch.org/blog/wincontinuelose-scenarios-and-executereplaceaudi)
- Publisher: Redwood Research (Independent observation)
- Document type: research_blog_post
- Index status: current
- Last scan status: unchanged
- Published: 2024-11-15
- Date provenance: page_metadata (high quality)
- Listing text: Win/continue/lose scenarios and execute/replace/audit protocols In this post, I’ll make a technical point that comes up when thinking about risks from scheming AIs from a control perspective. Control & Monitoring Buck Shlegeris November 15, 2024

### [The Rogue Replication Threat Model - METR](https://metr.org/blog/2024-11-12-rogue-replication-threat-model/)
- Publisher: METR (Independent observation)
- Document type: research_blog_post
- Index status: current
- Last scan status: unchanged
- Published: 2024-11-12
- Date provenance: url (medium quality)
- Listing text: The Rogue Replication Threat Model November 12, 2024 Thoughts on how AI agents might develop large and resilient rogue populations. Read more

### [Three sketches of ASL-4 safety case components](https://alignment.anthropic.com/2024/safety-cases/index.html)
- Publisher: Anthropic (Frontier-lab claim)
- Document type: research_blog_post
- Index status: current
- Last scan status: unchanged
- Published: 2024-11-05
- Date provenance: listing_page (medium quality)
- Listing text: Three sketches of ASL-4 safety case components We sketch out three hypothetical arguments one could make to rule out misalignment risks in powerful near-future models capable of sabotage. Published November 5th, 2024

### [c6a80a657af445f40e31afac050f3bf76d3b1404](https://assets.claude.com/c6a80a657af445f40e31afac050f3bf76d3b1404.pdf)
- Publisher: Anthropic (Frontier-lab claim)
- Document type: model_system_card
- Index status: current
- Last scan status: unchanged
- Published: 2024-10-22
- Date provenance: pdf_metadata (low quality)
- Model/system version: Claude 3
- Model identity provenance: curated card URL mapping
- Listing text: Read system card

### [c7822cdc35ad788ec87e14b3a9d45010f1f86c38](https://assets.claude.com/c7822cdc35ad788ec87e14b3a9d45010f1f86c38.pdf)
- Publisher: Anthropic (Frontier-lab claim)
- Document type: model_system_card
- Index status: current
- Last scan status: unchanged
- Published: 2024-10-22
- Date provenance: pdf_metadata (low quality)
- Model/system version: Claude 3.5 Haiku; Claude 3.5 Sonnet
- Model identity provenance: curated card URL mapping
- Listing text: Read system card

### [Sabotage evaluations for frontier models](https://www.anthropic.com/research/sabotage-evaluations)
- Publisher: Anthropic (Frontier-lab claim)
- Document type: research_blog_post
- Index status: current
- Last scan status: unchanged
- Published: 2024-10-18
- Date provenance: page_metadata (high quality)
- Updated: 2026-10-09
- Listing text: Sabotage evaluations for frontier models Benton et al. How well could AI models mislead us, or secretly sabotage tasks, if they were trying to? We describe a novel set of evaluations that test a model’s capacity for sabotage. Published October 18th, 2024

### [gpt-4-system-card](https://cdn.openai.com/papers/gpt-4-system-card.pdf)
- Publisher: OpenAI (Frontier-lab claim)
- Document type: model_system_card
- Index status: current
- Last scan status: unchanged
- Published: 2024-10-15
- Date provenance: pdf_metadata (low quality)
- Model/system version: GPT-4
- Model identity provenance: system-card title

### [Behavioral red-teaming is unlikely to produce clear, strong evidence that models aren't scheming](https://www.redwoodresearch.org/blog/behavioral-red-teaming-is-unlikely)
- Publisher: Redwood Research (Independent observation)
- Document type: research_blog_post
- Index status: current
- Last scan status: unchanged
- Published: 2024-10-10
- Date provenance: page_metadata (high quality)
- Listing text: Behavioral red-teaming is unlikely to produce clear, strong evidence that models aren't scheming One strategy for mitigating risk from schemers (that is, egregiously misaligned models that intentionally try to subvert your safety measures) is behavioral red-teaming (BRT). The basic version of this s...

### [A basic systems architecture for AI agents that do autonomous research](https://www.redwoodresearch.org/blog/a-basic-systems-architecture-for)
- Publisher: Redwood Research (Independent observation)
- Document type: research_blog_post
- Index status: current
- Last scan status: unchanged
- Published: 2024-09-26
- Date provenance: page_metadata (high quality)
- Listing text: A basic systems architecture for AI agents that do autonomous research And diagrams describing how threat scenarios involving misaligned AI involve compromising the system in different places. Control & Monitoring Buck Shlegeris September 26, 2024

### [How to prevent collusion when using untrusted models to monitor each other](https://www.redwoodresearch.org/blog/how-to-prevent-collusion-when-using)
- Publisher: Redwood Research (Independent observation)
- Document type: research_blog_post
- Index status: current
- Last scan status: unchanged
- Published: 2024-09-25
- Date provenance: page_metadata (high quality)
- Listing text: How to prevent collusion when using untrusted models to monitor each other Suppose you’ve trained a really clever AI model, and you’re planning to deploy it in an agent scaffold that allows it to run code or take other actions. You’re worried that this model is scheming, and you’re worried that it m...

### [OpenAI o1 System Card](https://openai.com/index/openai-o1-system-card/)
- Publisher: OpenAI (Frontier-lab claim)
- Document type: model_system_card
- Index status: current
- Last scan status: changed
- Published: 2024-09-12
- Date provenance: page_text (medium quality)
- Model/system version: OpenAI o1
- Model identity provenance: system-card title

### [Would catching your AIs trying to escape convince AI developers to slow down or undeploy?](https://www.redwoodresearch.org/blog/would-catching-your-ais-trying-to)
- Publisher: Redwood Research (Independent observation)
- Document type: research_blog_post
- Index status: current
- Last scan status: unchanged
- Published: 2024-08-26
- Date provenance: page_metadata (high quality)
- Listing text: Would catching your AIs trying to escape convince AI developers to slow down or undeploy? I'm not so sure. AI strategy and futurism Buck Shlegeris August 26, 2024

### [Fields that I reference when thinking about AI takeover prevention](https://www.redwoodresearch.org/blog/fields-that-i-reference-when-thinking)
- Publisher: Redwood Research (Independent observation)
- Document type: research_blog_post
- Index status: current
- Last scan status: unchanged
- Published: 2024-08-13
- Date provenance: page_metadata (high quality)
- Listing text: Fields that I reference when thinking about AI takeover prevention Is AI takeover like a nuclear meltdown? A coup? A plane crash? AI strategy and futurism Threat modeling Buck Shlegeris August 13, 2024

### [An update on our general capability evaluations - METR](https://metr.org/blog/2024-08-06-update-on-evaluations/)
- Publisher: METR (Independent observation)
- Document type: research_blog_post
- Index status: current
- Last scan status: unchanged
- Published: 2024-08-06
- Date provenance: url (medium quality)
- Listing text: An update on our general capability evaluations August 6, 2024 More tasks, human baselines, and preliminary results for GPT-4 and Claude. Read more

### [fed9cc193a14b84131812372d8d5857f8f304c52](https://assets.claude.com/fed9cc193a14b84131812372d8d5857f8f304c52.pdf)
- Publisher: Anthropic (Frontier-lab claim)
- Document type: model_system_card
- Index status: current
- Last scan status: unchanged
- Published: 2024-06-20
- Date provenance: pdf_metadata (low quality)
- Model/system version: Claude 3.5 Sonnet
- Model identity provenance: curated card URL mapping
- Listing text: Read system card

### [f2986af8d052f26236f6251da62d16172cfabd6e](https://assets.claude.com/f2986af8d052f26236f6251da62d16172cfabd6e.pdf)
- Publisher: Anthropic (Frontier-lab claim)
- Document type: model_system_card
- Index status: current
- Last scan status: unchanged
- Published: 2024-06-19
- Date provenance: pdf_metadata (low quality)
- Model/system version: Claude 3.0 Opus
- Model identity provenance: curated card URL mapping

### [Getting 50% (SoTA) on ARC-AGI with GPT-4o](https://www.redwoodresearch.org/blog/getting-50-sota-on-arc-agi-with-gpt)
- Publisher: Redwood Research (Independent observation)
- Document type: research_blog_post
- Index status: current
- Last scan status: unchanged
- Published: 2024-06-17
- Date provenance: page_metadata (high quality)
- Listing text: Getting 50% (SoTA) on ARC-AGI with GPT-4o You can just draw more samples Science & Mitigations Ryan Greenblatt June 17, 2024

### [Sycophancy to subterfuge : Investigating reward tampering in language models](https://www.anthropic.com/research/reward-tampering)
- Publisher: Anthropic (Frontier-lab claim)
- Document type: research_blog_post
- Index status: current
- Last scan status: unchanged
- Published: 2024-06-17
- Date provenance: page_metadata (high quality)
- Updated: 2026-11-13
- Listing text: Sycophancy to subterfuge: Investigating reward-tampering in large language models Denison et al. We show AI models can learn to hack their own reward system, by generalization from training in simpler settings. Published June 17th, 2024

### [Access to powerful AI might make computer security radically easier](https://www.redwoodresearch.org/blog/access-to-powerful-ai-might-make)
- Publisher: Redwood Research (Independent observation)
- Document type: research_blog_post
- Index status: current
- Last scan status: unchanged
- Published: 2024-06-10
- Date provenance: page_metadata (high quality)
- Listing text: Access to powerful AI might make computer security radically easier AI might be really helpful for reducing security risk. Control & Monitoring AI strategy and futurism Buck Shlegeris June 10, 2024

### [AI catastrophes and rogue deployments](https://www.redwoodresearch.org/blog/ai-catastrophes-and-rogue-deployments)
- Publisher: Redwood Research (Independent observation)
- Document type: research_blog_post
- Index status: current
- Last scan status: unchanged
- Published: 2024-06-03
- Date provenance: page_metadata (high quality)
- Listing text: AI catastrophes and rogue deployments It’s interesting to classify possible AI catastrophes based on whether or not they involve a "rogue deployment". Threat modeling Buck Shlegeris June 3, 2024

### [Preventing model exfiltration with upload limits](https://www.redwoodresearch.org/blog/preventing-model-exfiltration-with)
- Publisher: Redwood Research (Independent observation)
- Document type: research_blog_post
- Index status: current
- Last scan status: unchanged
- Published: 2024-05-08
- Date provenance: page_metadata (high quality)
- Listing text: Preventing model exfiltration with upload limits Unlike most files you might want to secure, model weights are extremely big. This might make them much easier to secure. Control & Monitoring Ryan Greenblatt May 8, 2024

### [Untrusted smart models and trusted dumb models](https://www.redwoodresearch.org/blog/untrusted-smart-models-and-trusted)
- Publisher: Redwood Research (Independent observation)
- Document type: research_blog_post
- Index status: current
- Last scan status: unchanged
- Published: 2024-05-07
- Date provenance: page_metadata (high quality)
- Listing text: Untrusted smart models and trusted dumb models The easiest way to be sure an AI isn't scheming against you is to note that it's too dumb to pull that off. What happens if that's the only way we have to rule out scheming? Control & Monitoring Buck Shlegeris May 7, 2024

### [Managing catastrophic misuse without robust AI](https://www.redwoodresearch.org/blog/managing-catastrophic-misuse-without)
- Publisher: Redwood Research (Independent observation)
- Document type: research_blog_post
- Index status: current
- Last scan status: unchanged
- Published: 2024-05-07
- Date provenance: page_metadata (high quality)
- Listing text: Managing catastrophic misuse without robust AI How could an AI lab serving AIs to customers manage catastrophic misuse without solving adversarial robustness? Control & Monitoring Ryan Greenblatt , Buck Shlegeris May 7, 2024

### [Catching AIs red-handed](https://www.redwoodresearch.org/blog/catching-ais-red-handed)
- Publisher: Redwood Research (Independent observation)
- Document type: research_blog_post
- Index status: current
- Last scan status: unchanged
- Published: 2024-05-07
- Date provenance: page_metadata (high quality)
- Listing text: Catching AIs red-handed If your AIs are trying to escape, it's crucial to think about whether you can catch them before they succeed, because catching them red-handed gives you lots of options you didn't have before. Threat modeling Control & Monitoring Buck Shlegeris , Ryan Greenblatt May 7, 2024

### [The case for ensuring that powerful AIs are controlled](https://www.redwoodresearch.org/blog/the-case-for-ensuring-that-powerful)
- Publisher: Redwood Research (Independent observation)
- Document type: research_blog_post
- Index status: current
- Last scan status: unchanged
- Published: 2024-05-07
- Date provenance: page_metadata (high quality)
- Listing text: The case for ensuring that powerful AIs are controlled Labs should make sure that powerful models can't cause unacceptably bad outcomes even if the AIs try to. Control & Monitoring Buck Shlegeris , Ryan Greenblatt May 7, 2024

### [Simple probes can catch sleeper agents](https://www.anthropic.com/research/probes-catch-sleeper-agents)
- Publisher: Anthropic (Frontier-lab claim)
- Document type: research_blog_post
- Index status: current
- Last scan status: unchanged
- Published: 2024-04-23
- Date provenance: page_metadata (high quality)
- Updated: 2026-10-09
- Listing text: Simple probes can catch sleeper agents We find that probing, a simple interpretability technique, can detect when backdoored “sleeper agent” models are about to behave dangerously, after they pretend to be safe in training. Published April 23rd, 2024

### [Many-shot jailbreaking](https://www.anthropic.com/research/many-shot-jailbreaking)
- Publisher: Anthropic (Frontier-lab claim)
- Document type: research_blog_post
- Index status: current
- Last scan status: unchanged
- Published: 2024-04-02
- Date provenance: page_metadata (high quality)
- Updated: 2026-11-13
- Listing text: Many-shot jailbreaking Anil et al. We study a long-context jailbreaking technique that is effective on most large language models, including those developed by Anthropic and many of our peers. Published April 2nd, 2024

### [Example autonomy evaluation protocol - METR](https://metr.org/blog/2024-03-15-example-autonomy-evaluation-protocol/)
- Publisher: METR (Independent observation)
- Document type: research_blog_post
- Index status: current
- Last scan status: unchanged
- Published: 2024-03-15
- Date provenance: url (medium quality)
- Listing text: Example autonomy evaluation protocol March 15, 2024 An example protocol for the whole evaluation process, based on our task suite, elicitation protocol, and scoring methods. Read more

### [Guidelines for capability elicitation - METR](https://metr.org/blog/2024-03-15-guidelines-for-capability-elicitation/)
- Publisher: METR (Independent observation)
- Document type: research_blog_post
- Index status: current
- Last scan status: unchanged
- Published: 2024-03-15
- Date provenance: url (medium quality)
- Listing text: Guidelines for capability elicitation March 15, 2024 Priorities for approximating the full potential capability of an AI agent, and recommended checks for evaluation validity. Read more

### [Measuring the impact of post-training enhancements - METR](https://metr.org/blog/2024-03-15-measuring-post-impact-enhancements/)
- Publisher: METR (Independent observation)
- Document type: research_blog_post
- Index status: current
- Last scan status: unchanged
- Published: 2024-03-15
- Date provenance: url (medium quality)
- Listing text: Measuring the impact of post-training enhancements March 15, 2024 A brief research report outlining quantitative research which could inform the "safety margin" to add to take into account further post-training enhancements to agent capability. Read more

### [Autonomy Evaluation Resources - METR](https://metr.org/blog/2024-03-13-autonomy-evaluation-resources/)
- Publisher: METR (Independent observation)
- Document type: research_blog_post
- Index status: current
- Last scan status: unchanged
- Published: 2024-03-13
- Date provenance: url (medium quality)
- Listing text: Autonomy Evaluation Resources March 15, 2024 A collection of resources for evaluating potentially dangerous autonomous capabilities of frontier models. Read more

### [Portable Evaluation Tasks via the METR Task Standard](https://metr.org/blog/2024-02-29-metr-task-standard/)
- Publisher: METR (Independent observation)
- Document type: research_blog_post
- Index status: current
- Last scan status: unchanged
- Published: 2024-02-29
- Date provenance: url (medium quality)
- Listing text: Portable Evaluation Tasks via the METR Task Standard February 29, 2024 METR has published a standard way to define tasks for evaluating the capabilities of AI agents. Read more

### [Sleeper Agents : Training deceptive LLMs that persist through safety training](https://www.anthropic.com/research/sleeper-agents-training-deceptive-llms-that-persist-through-safety-training)
- Publisher: Anthropic (Frontier-lab claim)
- Document type: research_blog_post
- Index status: current
- Last scan status: unchanged
- Published: 2024-01-14
- Date provenance: page_metadata (high quality)
- Updated: 2026-10-13
- Listing text: Sleeper agents: Training deceptive LLMs that persist through safety training Hubinger et al. We train LLMs to act secretly malicious. We find that, despite our best efforts at alignment training, deception still slipped through. Published January 14th, 2024

### [Specific versus general principles for Constitutional AI](https://www.anthropic.com/research/specific-versus-general-principles-for-constitutional-ai)
- Publisher: Anthropic (Frontier-lab claim)
- Document type: research_blog_post
- Index status: current
- Last scan status: unchanged
- Published: 2023-10-24
- Date provenance: page_metadata (high quality)
- Updated: 2026-09-28
- Listing text: Specific versus general principles for Constitutional AI Kundu et al. We test whether models can learn general ethical behaviors from only a single written principle, roughly stated as “do what’s best for humanity.” Published October 24th, 2023

### [Towards understanding sycophancy in language models](https://www.anthropic.com/research/towards-understanding-sycophancy-in-language-models)
- Publisher: Anthropic (Frontier-lab claim)
- Document type: research_blog_post
- Index status: current
- Last scan status: unchanged
- Published: 2023-10-23
- Date provenance: page_metadata (high quality)
- Updated: 2026-09-28
- Listing text: Towards understanding sycophancy in language models Sharma et al. AI assistants are trained to give responses that humans like. We show that these systems frequently produce ‘sycophantic’ responses that appeal to users but are inaccurate. Our analysis suggests human feedback contributes to this beha...

### [Studying large language model generalization with influence functions](https://www.anthropic.com/research/studying-large-language-model-generalization-with-influence-functions)
- Publisher: Anthropic (Frontier-lab claim)
- Document type: research_blog_post
- Index status: current
- Last scan status: unchanged
- Published: 2023-08-08
- Date provenance: page_metadata (high quality)
- Updated: 2026-09-28
- Listing text: Studying large language model generalization with influence functions Grosse et al. We use influence functions to find training examples that contribute to a given model output. Published August 8th, 2023

### [Tracing model outputs to the training data](https://www.anthropic.com/research/influence-functions)
- Publisher: Anthropic (Frontier-lab claim)
- Document type: research_blog_post
- Index status: current
- Last scan status: unchanged
- Published: 2023-08-08
- Date provenance: page_metadata (high quality)
- Updated: 2026-10-09
- Listing text: Tracing model outputs to the training data We present a summary of Studying Large Language Model Generalization with Influence Functions . Published August 8th, 2023

### [New report: Evaluating Language-Model Agents on Realistic Autonomous Tasks - METR](https://metr.org/blog/2023-08-01-new-report/)
- Publisher: METR (Independent observation)
- Document type: research_blog_post
- Index status: current
- Last scan status: unchanged
- Published: 2023-08-01
- Date provenance: url (medium quality)
- Listing text: New report: Evaluating Language-Model Agents on Realistic Autonomous Tasks July 31, 2023 We have just released our first public report. It introduces methodology for assessing the capacity of LLM agents to acquire resources, create copies of themselves, and adapt to novel challenges they encounter i...

### [Measuring faithfulness in Chain-of-Thought reasoning](https://www.anthropic.com/research/measuring-faithfulness-in-chain-of-thought-reasoning)
- Publisher: Anthropic (Frontier-lab claim)
- Document type: research_blog_post
- Index status: current
- Last scan status: changed
- Published: 2023-07-18
- Date provenance: page_metadata (high quality)
- Updated: 2026-09-28
- Listing text: Measuring faithfulness in chain-of-thought reasoning Lanham et al. We investigate hypotheses for how language models’ Chain-of-Thought (CoT) reasoning may be unfaithful, by examining how the model predictions change when we intervene on the CoT (e.g., by adding mistakes or paraphrasing it). Publishe...

### [Question decomposition improves the faithfulness of model-generated reasoning](https://www.anthropic.com/research/question-decomposition-improves-the-faithfulness-of-model-generated-reasoning)
- Publisher: Anthropic (Frontier-lab claim)
- Document type: research_blog_post
- Index status: current
- Last scan status: unchanged
- Published: 2023-07-18
- Date provenance: page_metadata (high quality)
- Updated: 2026-09-28
- Listing text: Question decomposition improves the faithfulness of model-generated reasoning Radhakrishnan et al. To improve the faithfulness of Chain-of-Thought (CoT) reasoning, we have models generate their CoT by decomposing questions into subquestions. Published July 18th, 2023

### [bd2a28d2535bfb0494cc8e2a3bf135d2e7523226](https://assets.claude.com/bd2a28d2535bfb0494cc8e2a3bf135d2e7523226.pdf)
- Publisher: Anthropic (Frontier-lab claim)
- Document type: model_system_card
- Index status: current
- Last scan status: unchanged
- Published: 2023-07-10
- Date provenance: pdf_metadata (low quality)
- Model/system version: Claude 2
- Model identity provenance: curated card URL mapping
- Listing text: Read system card

### [Update on ARC's recent eval efforts - METR](https://metr.org/blog/2023-03-18-update-on-recent-evals/)
- Publisher: METR (Independent observation)
- Document type: research_blog_post
- Index status: current
- Last scan status: unchanged
- Published: 2023-03-18
- Date provenance: url (medium quality)
- Listing text: Update on ARC's recent eval efforts March 17, 2023 More information about ARC's evaluations of GPT-4 and Claude Read more

### [Discovering Language Model Behaviors with Model-Written Evaluations](https://www.anthropic.com/research/discovering-language-model-behaviors-with-model-written-evaluations)
- Publisher: Anthropic (Frontier-lab claim)
- Document type: research_blog_post
- Index status: current
- Last scan status: changed
- Published: 2022-12-19
- Date provenance: page_metadata (high quality)
- Updated: 2026-09-28
- Listing text: Discovering language model behaviors with model-written evaluations Perez et al. We develop an automated way to generate language model (LM) evaluations with LMs, significantly reducing the effort involved. We test LMs using >150 LM-written evaluations, uncovering novel LM behaviors. Published Decem...

### [Constitutional AI : Harmlessness from AI feedback](https://www.anthropic.com/research/constitutional-ai-harmlessness-from-ai-feedback)
- Publisher: Anthropic (Frontier-lab claim)
- Document type: research_blog_post
- Index status: current
- Last scan status: unchanged
- Published: 2022-12-15
- Date provenance: page_metadata (high quality)
- Updated: 2026-09-28
- Listing text: Constitutional AI: Harmlessness from AI feedback Bai et al. We introduce Constitutional AI, allowing us to give language models explicit values determined by a constitution, rather than values determined implicitly via large-scale human feedback. Published December 15th, 2022

### [Measuring progress on scalable oversight for large language models](https://www.anthropic.com/research/measuring-progress-on-scalable-oversight-for-large-language-models)
- Publisher: Anthropic (Frontier-lab claim)
- Document type: research_blog_post
- Index status: current
- Last scan status: changed
- Published: 2022-11-04
- Date provenance: page_metadata (high quality)
- Updated: 2026-09-28
- Listing text: Measuring progress on scalable oversight for large language models Bowman et al. We show how humans could use AI systems to better oversee other AI systems, and demonstrate some proof-of-concept results where a language model improves human performance at a task. Published November 4th, 2022

### [Language models (mostly) know what they know](https://www.anthropic.com/research/language-models-mostly-know-what-they-know)
- Publisher: Anthropic (Frontier-lab claim)
- Document type: research_blog_post
- Index status: current
- Last scan status: unchanged
- Published: 2022-07-11
- Date provenance: page_metadata (high quality)
- Updated: 2026-09-28
- Listing text: Language models (mostly) know what they know Kadavath et al. We show that language models can evaluate whether what they say is true, and predict ahead of time whether they’ll be able to answer questions correctly. Published July 11th, 2022

### [Training a Helpful and Harmless Assistant with Reinforcement Learning from Human Feedback](https://www.anthropic.com/research/training-a-helpful-and-harmless-assistant-with-reinforcement-learning-from-human-feedback)
- Publisher: Anthropic (Frontier-lab claim)
- Document type: research_blog_post
- Index status: current
- Last scan status: changed
- Published: 2022-04-12
- Date provenance: page_metadata (high quality)
- Updated: 2026-09-28
- Listing text: Training a helpful and harmless assistant with reinforcement learning from human feedback Bai et al. We train a natural language assistant to be more helpful and harmless by using reinforcement learning from human feedback (RLHF). Published April 12th, 2022

### [9ff93dfa8f445c932415d335c88852ef47f1201e](https://assets.claude.com/9ff93dfa8f445c932415d335c88852ef47f1201e.pdf)
- Publisher: Anthropic (Frontier-lab claim)
- Document type: model_system_card
- Index status: current
- Last scan status: unchanged
- Published: date unknown
- Date provenance: none (none quality)
- Model/system version: Claude 3.7 Sonnet
- Model identity provenance: curated card URL mapping
- Listing text: Read system card

### [AI Control](https://www.redwoodresearch.org/research/ai-control)
- Publisher: Redwood Research (Independent observation)
- Document type: research_report
- Index status: current
- Last scan status: unchanged
- Published: date unknown
- Date provenance: none (none quality)
- Listing date text: Dec 2023 (no exact publication day)
- Listing text: Paper · Dec 2023 AI Control Improving Safety Despite Intentional Subversion Our research introduces and evaluates protocols designed to be robust even when AI models are trying to deceive us. Using GPT-4 as a stand-in for a potentially deceptive model, we tested strategies to detect hidden backdoors...

### [Addendum to GPT‑4o System Card: 4o image generation](https://openai.com/index/gpt-4o-image-generation-system-card-addendum/)
- Publisher: OpenAI (Frontier-lab claim)
- Document type: model_system_card
- Index status: current
- Last scan status: changed
- Published: date unknown
- Date provenance: none (none quality)
- Model/system version: GPT-4o
- Model identity provenance: system-card title

### [Addendum to OpenAI o3 and o4-mini system card: Codex](https://openai.com/index/o3-o4-mini-codex-system-card-addendum/)
- Publisher: OpenAI (Frontier-lab claim)
- Document type: model_system_card
- Index status: current
- Last scan status: changed
- Published: date unknown
- Date provenance: none (none quality)
- Model/system version: OpenAI o3; OpenAI o4-mini
- Model identity provenance: system-card title

### [Addendum to OpenAI o3 and o4-mini system card: OpenAI o3 Operator](https://openai.com/index/o3-o4-mini-system-card-addendum-operator-o3/)
- Publisher: OpenAI (Frontier-lab claim)
- Document type: model_system_card
- Index status: current
- Last scan status: changed
- Published: date unknown
- Date provenance: none (none quality)
- Model/system version: OpenAI o3; OpenAI o4-mini
- Model identity provenance: system-card title

### [Anthropic's Responsible Scaling Policy, Version 1.0](https://assets.claude.com/1adf000c8f675958c2ee23805d91aaade1cd4613.pdf)
- Publisher: Anthropic (Frontier-lab claim)
- Document type: policy
- Index status: current
- Last scan status: unchanged
- Published: date unknown
- Date provenance: none (none quality)
- Listing text: Version 1.0

### [Anthropic’s Responsible Scaling Policy (version 2.1)](https://assets.claude.com/17310f6d70ae5627f55313ed067afc1a762a4068.pdf)
- Publisher: Anthropic (Frontier-lab claim)
- Document type: policy
- Index status: current
- Last scan status: unchanged
- Published: date unknown
- Date provenance: none (none quality)
- Listing text: Version 2.1

### [Anthropic’s Responsible Scaling Policy (version 3.0)](https://anthropic.com/responsible-scaling-policy/rsp-v3-0)
- Publisher: Anthropic (Frontier-lab claim)
- Document type: policy
- Index status: current
- Last scan status: unchanged
- Published: date unknown
- Date provenance: none (none quality)
- Listing text: Version 3.0

### [Anthropic’s Responsible Scaling Policy (version 3.2)](https://assets.claude.com/28c6241900d90410628a8a2003a5572faae4365a.pdf)
- Publisher: Anthropic (Frontier-lab claim)
- Document type: policy
- Index status: current
- Last scan status: unchanged
- Published: date unknown
- Date provenance: none (none quality)
- Listing text: Version 3.2

### [Anthropic’s Responsible Scaling Policy, October 15, 2024](https://assets.claude.com/616dee633636e5bd309cb73aed8622e80fe47839.pdf)
- Publisher: Anthropic (Frontier-lab claim)
- Document type: policy
- Index status: current
- Last scan status: unchanged
- Published: date unknown
- Date provenance: none (none quality)
- Listing text: Version 2.0

### [Claude 4 System Card](https://assets.claude.com/07b2a3f9902ee19fe39a36ca638e5ae987bc64dd.pdf)
- Publisher: Anthropic (Frontier-lab claim)
- Document type: model_system_card
- Index status: current
- Last scan status: unchanged
- Published: date unknown
- Date provenance: none (none quality)
- Model/system version: Claude 4
- Model identity provenance: system-card title
- Listing text: Read system card

### [Claude 4.1 System Card](https://assets.claude.com/9fa30625273bafdf5af82c93719d7ca606485a16.pdf)
- Publisher: Anthropic (Frontier-lab claim)
- Document type: model_system_card
- Index status: current
- Last scan status: unchanged
- Published: date unknown
- Date provenance: none (none quality)
- Model/system version: Claude 4.1
- Model identity provenance: system-card title
- Listing text: Read system card

### [Claude Fable 5 & Claude Mythos 5 System Card](https://anthropic.com/claude-fable-5-mythos-5-system-card)
- Publisher: Anthropic (Frontier-lab claim)
- Document type: model_system_card
- Index status: current
- Last scan status: unchanged
- Published: date unknown
- Date provenance: none (none quality)
- Model/system version: Claude Fable 5; Claude Mythos 5
- Model identity provenance: system-card title
- Listing text: Read system card

### [Claude Fable 5.1 & Claude Mythos 5.1 System Card](https://www.anthropic.com/claude-fable-5-1-mythos-5-1-system-card)
- Publisher: Anthropic (Frontier-lab claim)
- Document type: model_system_card
- Index status: current
- Last scan status: unchanged
- Published: date unknown
- Date provenance: none (none quality)
- Model/system version: Claude Fable 5.1; Claude Mythos 5.1
- Model identity provenance: system-card title
- Listing text: Read system card

### [Claude Fable 5.2 & Claude Mythos 5.2 System Card](https://www.anthropic.com/claude-fable-5-2-mythos-5-2-system-card)
- Publisher: Anthropic (Frontier-lab claim)
- Document type: model_system_card
- Index status: current
- Last scan status: unchanged
- Published: date unknown
- Date provenance: none (none quality)
- Model/system version: Claude Fable 5.2; Claude Mythos 5.2
- Model identity provenance: system-card title
- Listing text: Read system card

### [Claude Haiku 4.5 System Card](https://assets.claude.com/7aad69bf12627d42234e01ee7c36305dc2f6a970.pdf)
- Publisher: Anthropic (Frontier-lab claim)
- Document type: model_system_card
- Index status: current
- Last scan status: unchanged
- Published: date unknown
- Date provenance: none (none quality)
- Model/system version: Claude Haiku 4.5
- Model identity provenance: system-card title
- Listing text: Read system card

### [Claude Haiku 5.5 System Card](https://www.anthropic.com/claude-haiku-5-5-system-card)
- Publisher: Anthropic (Frontier-lab claim)
- Document type: model_system_card
- Index status: current
- Last scan status: unchanged
- Published: date unknown
- Date provenance: none (none quality)
- Model/system version: Claude Haiku 5.5
- Model identity provenance: system-card title
- Listing text: Read system card

### [Claude Mythos Preview System Card](https://www.anthropic.com/claude-mythos-preview-system-card)
- Publisher: Anthropic (Frontier-lab claim)
- Document type: model_system_card
- Index status: current
- Last scan status: unchanged
- Published: date unknown
- Date provenance: none (none quality)
- Model/system version: Claude Mythos Preview
- Model identity provenance: system-card title
- Listing text: Read system card

### [Claude Opus 4.5 System Card](https://assets.claude.com/bf10f64990cfda0ba858290be7b8cc6317685f47.pdf)
- Publisher: Anthropic (Frontier-lab claim)
- Document type: model_system_card
- Index status: current
- Last scan status: unchanged
- Published: date unknown
- Date provenance: none (none quality)
- Model/system version: Claude Opus 4.5
- Model identity provenance: system-card title
- Listing text: Read system card

### [Claude Opus 4.8 System Card](https://anthropic.com/claude-opus-4-8-system-card)
- Publisher: Anthropic (Frontier-lab claim)
- Document type: model_system_card
- Index status: current
- Last scan status: unchanged
- Published: date unknown
- Date provenance: none (none quality)
- Model/system version: Claude Opus 4.8
- Model identity provenance: system-card title
- Listing text: Read system card

### [Claude Opus 5 System Card](https://anthropic.com/claude-opus-5-system-card)
- Publisher: Anthropic (Frontier-lab claim)
- Document type: model_system_card
- Index status: current
- Last scan status: unchanged
- Published: date unknown
- Date provenance: none (none quality)
- Model/system version: Claude Opus 5
- Model identity provenance: system-card title
- Listing text: Read system card

### [Claude Opus 5.5 System Card](https://www.anthropic.com/claude-opus-5-5-system-card)
- Publisher: Anthropic (Frontier-lab claim)
- Document type: model_system_card
- Index status: current
- Last scan status: unchanged
- Published: date unknown
- Date provenance: none (none quality)
- Model/system version: Claude Opus 5.5
- Model identity provenance: system-card title
- Listing text: Read system card

### [Claude Opus 5.6 and Sonnet 5.6 System Card](https://www.anthropic.com/document/claude-opus-5-6-sonnet-5-6-system-card)
- Publisher: Anthropic (Frontier-lab claim)
- Document type: model_system_card
- Index status: current
- Last scan status: unchanged
- Published: date unknown
- Date provenance: none (none quality)
- Model/system version: Claude Opus 5.6; Claude Sonnet 5.6
- Model identity provenance: system-card title
- Listing text: Read system card

### [Claude Sonnet 4.5 System Card](https://assets.claude.com/963373e433e489a87a10c823c52a0a013e9172dd.pdf)
- Publisher: Anthropic (Frontier-lab claim)
- Document type: model_system_card
- Index status: current
- Last scan status: unchanged
- Published: date unknown
- Date provenance: none (none quality)
- Model/system version: Claude Sonnet 4.5
- Model identity provenance: system-card title
- Listing text: Read system card

### [Claude Sonnet 5.5 System Card](https://www.anthropic.com/claude-sonnet-5-5-system-card)
- Publisher: Anthropic (Frontier-lab claim)
- Document type: model_system_card
- Index status: current
- Last scan status: unchanged
- Published: date unknown
- Date provenance: none (none quality)
- Model/system version: Claude Sonnet 5.5
- Model identity provenance: system-card title
- Listing text: Read system card

### [Deep research System Card](https://openai.com/index/deep-research-system-card/)
- Publisher: OpenAI (Frontier-lab claim)
- Document type: model_system_card
- Index status: current
- Last scan status: changed
- Published: date unknown
- Date provenance: none (none quality)

### [GPT-6 Astra: A new generation of intelligence](https://openai.com/index/gpt-6-astra/)
- Publisher: OpenAI (Frontier-lab claim)
- Document type: research_blog_post
- Index status: current
- Last scan status: changed
- Published: date unknown
- Date provenance: none (none quality)
- Listing text: GPT-6 Astra

### [GPT-6.3 Astra](https://openai.com/index/introducing-gpt-6-3-astra/)
- Publisher: OpenAI (Frontier-lab claim)
- Document type: research_blog_post
- Index status: current
- Last scan status: changed
- Published: date unknown
- Date provenance: none (none quality)
- Listing text: GPT-6.3 Astra

### [GPT‑4o System Card](https://openai.com/index/gpt-4o-system-card/)
- Publisher: OpenAI (Frontier-lab claim)
- Document type: model_system_card
- Index status: current
- Last scan status: changed
- Published: date unknown
- Date provenance: none (none quality)
- Model/system version: GPT-4o
- Model identity provenance: system-card title

### [Introducing GPT-6.2 Astra and Sol](https://openai.com/index/introducing-gpt-6-2-astra-sol/)
- Publisher: OpenAI (Frontier-lab claim)
- Document type: research_blog_post
- Index status: current
- Last scan status: changed
- Published: date unknown
- Date provenance: none (none quality)
- Listing text: GPT-6.2

### [Meet LASER: Recursive sampling for safer conversations](https://openai.com/safety-alignment/laser/)
- Publisher: OpenAI (Frontier-lab claim)
- Document type: research_blog_post
- Index status: current
- Last scan status: changed
- Published: date unknown
- Date provenance: none (none quality)

### [OpenAI GPT‑4.5 System Card](https://openai.com/index/gpt-4-5-system-card/)
- Publisher: OpenAI (Frontier-lab claim)
- Document type: model_system_card
- Index status: current
- Last scan status: changed
- Published: date unknown
- Date provenance: none (none quality)
- Model/system version: GPT-4.5
- Model identity provenance: system-card title

### [OpenAI o3 and o4-mini System Card](https://openai.com/index/o3-o4-mini-system-card/)
- Publisher: OpenAI (Frontier-lab claim)
- Document type: model_system_card
- Index status: current
- Last scan status: changed
- Published: date unknown
- Date provenance: none (none quality)
- Model/system version: OpenAI o3; OpenAI o4-mini
- Model identity provenance: system-card title

### [OpenAI o3‑mini System Card](https://openai.com/index/o3-mini-system-card/)
- Publisher: OpenAI (Frontier-lab claim)
- Document type: model_system_card
- Index status: current
- Last scan status: changed
- Published: date unknown
- Date provenance: none (none quality)
- Model/system version: OpenAI o3-mini
- Model identity provenance: system-card title

### [Operator System Card](https://openai.com/index/operator-system-card/)
- Publisher: OpenAI (Frontier-lab claim)
- Document type: model_system_card
- Index status: current
- Last scan status: changed
- Published: date unknown
- Date provenance: none (none quality)

### [RSP Noncompliance Reporting and Anti-Retaliation Policy v 3.3 [REDACTED]](https://assets.claude.com/b7a5629e40b391b2adfb4cc8c0888ac9d6bfddf6.pdf)
- Publisher: Anthropic (Frontier-lab claim)
- Document type: policy
- Index status: current
- Last scan status: unchanged
- Published: date unknown
- Date provenance: none (none quality)
- Listing text: See the PDF

### [Sora System Card](https://openai.com/index/sora-system-card/)
- Publisher: OpenAI (Frontier-lab claim)
- Document type: model_system_card
- Index status: current
- Last scan status: changed
- Published: date unknown
- Date provenance: none (none quality)
- Model/system version: Sora
- Model identity provenance: system-card title
