# Hazard log — local synthetic demonstrator

**Not clinically validated. Not for patient care. Not a DCB0129 safety case.**

| ID | Hazard | Cause | Mitigation in this repository | Residual |
| --- | --- | --- | --- | --- |
| H1 | Missed unseen symptom wording | Closed lexicon | Eval-v2/v3 Track B published; local LLM comparison | High for rules |
| H2 | False current finding from a clinic header | Title contains a symptom phrase | Header skip when the same surface appears later | Medium |
| H3 | Wrong assertion | Scope, pseudo-negation, `rule out` | General rules plus published failures | Medium |
| H4 | Real identifiers in a pasted note | User error | Pseudonymise before model context; refuse care use | High if real data are pasted |
| H5 | Over-trust of synthetic scores | 1.0 closed-template table | README labels eval-v2/v3 as harder checks | Medium |
| H6 | Veterinary or other profile used as human | Wrong profile | Fail closed | Low |
| H7 | Direct identifier processed or logged | Real note pasted into the service | Pattern refusal, redacted input errors and event-only audit; extracted spans persist | High if refusal is bypassed |
| H8 | Continued use after a safety incident | No stop control | Local kill switch returns 503 | Medium until a CSO owns it |
| H9 | A family mention becomes a patient finding | Misleading exchange metadata | Omit subject for non-patient mentions; no POS/NEG interpretation, invented event date or UK Core claim | Experiencer errors remain possible |
| H10 | Review silently overwritten or unaudited | Concurrent decision or failed event write | Conditional update and audit in one SQLite transaction, conflict returns 409 | Single-operator only, no independent audit authority |

This log is an engineering record. It is not clinical risk acceptance.
