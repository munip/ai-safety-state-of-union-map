# Broad-area image mapping

Source: [AI Safety broad areas.png](./AI%20Safety%20broad%20areas.png).
Each displayed technical or policy item maps to the stable topic ID in
`data/taxonomy.json`. The image organizes topics by area; a mapping does not
imply that the scope or wording has been independently validated.

| Image area | Image item | Taxonomy ID |
|---|---|---|
| Interpretability | Mechanistic interp | `mechanistic-interpretability` |
| Interpretability | SAEs and features | `sae-features` |
| Interpretability | Circuits | `circuits` |
| Interpretability | Probing | `probing` |
| Interpretability | Chain-of-thought faithfulness | `cot-faithfulness` |
| Interpretability | Representation engineering | `representation-engineering` |
| Evals & benchmarks | Dangerous capability evals | `dangerous-capability-evals` |
| Evals & benchmarks | Scheming and deception evals | `scheming-deception-evals` |
| Evals & benchmarks | Benchmark design | `benchmark-design` |
| Evals & benchmarks | Capability elicitation | `capability-elicitation` |
| Evals & benchmarks | Human uplift studies | `human-uplift` |
| Evals & benchmarks | Eval infrastructure | `eval-infrastructure` |
| Agent safety | Oversight of agents | `agent-oversight` |
| Agent safety | Tool and computer use | `tool-computer-use` |
| Agent safety | Sandboxing and permissions | `sandboxing-permissions` |
| Agent safety | Multi-agent dynamics | `multi-agent-dynamics` |
| Agent safety | Long-horizon tasks | `long-horizon-tasks` |
| Agent safety | Incident analysis | `incident-analysis` |
| Alignment theory | Scalable oversight | `scalable-oversight` |
| Alignment theory | Reward specification | `reward-specification` |
| Alignment theory | Learning from feedback | `learning-from-feedback` |
| Alignment theory | Agent foundations | `agent-foundations` |
| Alignment theory | Goal misgeneralization | `goal-misgeneralization` |
| Alignment theory | Model organisms | `model-organisms` |
| Robustness & adversarial | Jailbreak resistance | `jailbreak-resistance` |
| Robustness & adversarial | Adversarial training | `adversarial-training` |
| Robustness & adversarial | Prompt injection | `prompt-injection` |
| Robustness & adversarial | Unlearning | `unlearning` |
| Robustness & adversarial | Distribution shift | `distribution-shift` |
| Robustness & adversarial | Guardrails and filters | `guardrails-filters` |
| Governance & policy | Compute governance | `compute-governance` |
| Governance & policy | Standards and audits | `standards-audits` |
| Governance & policy | International coordination | `international-coordination` |
| Governance & policy | Liability | `liability` |
| Governance & policy | Release and access policy | `release-access-policy` |
| Governance & policy | Incident reporting | `incident-reporting` |
| Security & cyber | Model weight security | `model-weight-security` |
| Security & cyber | Infrastructure hardening | `infrastructure-hardening` |
| Security & cyber | Insider threat | `insider-threat` |
| Security & cyber | Supply chain | `supply-chain` |
| Security & cyber | Offensive cyber evals | `offensive-cyber-evals` |
| Biosecurity | Bio uplift evals | `bio-uplift-evals` |
| Biosecurity | Synthesis screening | `synthesis-screening` |
| Biosecurity | Pathogen surveillance | `pathogen-surveillance` |
| Biosecurity | Model safeguards for bio | `model-safeguards-bio` |
| Biosecurity | Biosecurity policy | `biosecurity-policy` |

The pilot additions `swarm-misalignment`, `collusion`, `reward-hacking`,
`cot-monitorability`, and `sandbagging` are not depicted in the image. Their
initial discovery provenance is recorded in `data/references.json` and
`docs/taxonomy-changelog.md`; those entries still need primary-literature
verification.
