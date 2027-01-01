# Annotation agreement — synthetic notes

**Independent human agreement has not been measured.** The new offline exercise is a way to rehearse labelling and adjudication. It is not a clinical validation set.

## Run a two-reader exercise

1. A coordinator runs `pixi run annotation-prepare` from a locked checkout. The command checks the v1 corpus against its builder and creates `artifacts/annotation/reader-A.html`, `reader-B.html` and `guide.md`. No AWS, model, web server or account is required.
2. Give each reader **only their own page and the same guide**. Record assignments separately. Do not send the repository, outputs or an answer key. The page has no network dependencies. Reader letters identify files; they cannot verify who did the work.
3. Each reader opens the HTML locally, selects the mention or enters character offsets, chooses four labels and adds it. Confirm each case, including explicit no-mention decisions. Download drafts to resume. No automatic saving. The final download contains case IDs, offsets, labels and completion state, not notes or names.
4. Return both completed files as `artifacts/annotation/reader-A.json` and `reader-B.json`. Keep the original files unchanged. Run `pixi run annotation-compare`. Wrong reader, changed pack or guide, duplicate spans, invalid offsets and missing or unfinished cases block comparison.
5. Preserve the resulting `agreement-<pair>.json` and the audit event **before adjudication**. An independent adjudicator should review the cases in `cases_to_adjudicate` using the same masked notes. Record the agreed labels, reason, guide version and unresolved issues separately. Do not rewrite the readers’ submissions. Keep the entire exercise local and out of Git.

### What is measured

The exercise draws two distinct training families per scenario across all 20 scenarios, in deterministic hash order. It uses 40 existing notes, not new clinical samples. Encounter serials are masked; all character offsets refer to that displayed copy. The exercise excludes qualifiers, codes and clinical interpretation.

No reader is ground truth. Typed span F1 is twice the number of shared case/start/end/type tuples divided by the total labels from both readers. Joint F1 additionally requires matching assertion, time and experiencer. Both scores are undefined (`null`) if neither reader marks any spans. Cases where both readers miss the same mention cannot be detected by agreement.

The paired agreement fraction and unweighted Cohen’s kappa for each context field are **conditional on matched typed spans**. A missing mention or wrong type affects F1 but does not enter kappa. Undefined kappa, including constant matching labels, is `null`. A boundary or type difference appears as two unmatched records, not necessarily two independent errors. Read the case list alongside scores.

## Historical subsets

### notes-v0.1

A 20-note subset is stored at `data/synthetic/notes-v0.1/double_annotate_subset.jsonl`.

### notes-v1.0

A 40-note subset is stored at `data/synthetic/notes-v1.0/double_annotate_subset.jsonl`. The generator takes the first 40 rows. All are in scenario 01 (present pain), so this subset cannot establish agreement across the other 19 scenarios. It has not been replaced or relabelled.

These subsets are **author second passes** on synthetic notes. They are not independent clinician agreement, not inter-rater reliability for care, and not clinical validation.

Current status:

- Pass 1: gold labels used to freeze each corpus version.
- Pass 2: the same author re-read the stored subset against the annotation guide and retained the gold labels.
- Independent second annotator: not recruited.
- Cohen's kappa / F1 against an independent human: **not established**.

Do not cite this file as evidence of clinical annotation quality.
