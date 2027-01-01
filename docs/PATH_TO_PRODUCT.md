# Path from teaching demonstrator to a clinical NLP product

**Not clinically validated. Not for patient care.**

The local lab needs Python 3.12 and Pixi. It runs on CPU without AWS, a GPU or model weights. The optional comparison uses local Ollama. Neither a larger model nor hosted infrastructure substitutes for independent evaluation.

## What would need to change

| Need | Why | Local substitute | Cloud / AWS? |
| --- | --- | --- | --- |
| Independent clinician annotation | Author gold cannot support a product claim | Second author pass is not enough | No |
| Held-out real or IG-approved de-identified notes | Synthetic scores do not transfer | Keep synthetic evaluation labelled as teaching | No, unless the data safe haven requires it |
| Clinical safety case | NHS use needs hazard ownership, not only unit tests | Draft hazard log only | No |
| Terminology licence | Real UK concept ranking needs SNOMED CT | Keep `SYN-ACS-*` | No |
| Multi-user hosting, secrets, backups, monitoring | A laptop demo is not an operated service | Local Docker | Optional. AWS is one hosting choice, not a requirement |
| Regulatory advice | Decision-support use may be a medical device | Keep the not-for-care boundary | No |

## Decision sequence

1. The product owner and a qualified clinical safety officer agree the [intended use](INTENDED_USE.md), excluded use, deployment setting and hazards. Obtain a documented regulatory assessment.
2. The data controller and information governance team approve a separate environment, access, lawful basis, data minimisation, retention and exit plan. Do not import care records into this repository or local lab.
3. Independent clinicians freeze the guide, annotate without model suggestions and adjudicate disagreements. Predefine the sample size, important subgroups, clinically material errors and stop criteria with a statistician.
4. Evaluate a locked release on patient-, site- and time-separated data. Include omitted mentions, uncertainty, reviewer workload, abstentions and subgroup uncertainty. Develop only on separate data.
5. Before any prospective work, obtain the relevant approvals and test access, restore, rollback, incident response and the [silent-trial protocol](SILENT_TRIAL_PROTOCOL.md). Keep shadow outputs away from care decisions.

All five gates remain open. Eval-v2 and eval-v3 are historical software evidence only.
