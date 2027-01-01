# Local review lab

This is a single-operator teaching tool for **fictional text only**. The public walkthrough cannot submit notes or access this service. Keep it on loopback. There is no clinical sign-off, multi-user identity or connection to a care system.

## Try the workflow

1. From the repository root, run `pixi install --locked` then `pixi run serve`.
2. Open [the local workspace](http://127.0.0.1:8088/). Supply the local key from `artifacts/local-review.key`. The launcher creates this file on first run unless you set `CLINICAL_NLP_API_KEY` yourself (minimum 24 characters; use a random value). Treat it as private. Do not put it in a URL, screenshot, issue or chat.
3. Extract the prefilled example. Inspect the highlighted source and compare every span, assertion, time and experiencer. Offsets are Unicode code points, inclusive start and exclusive end. The raw response includes an experimental FHIR R4-shaped preview of annotations, not verified clinical observations.
4. Select **Accept**, **Reject**, **Needs edit** or **Abstain**. A decision concerns the whole run, never a diagnosis. Needs edit flags the run; submit a separate run for a revision. Duplicate decisions are idempotent. Conflicting writes return 409. Decisions never train the extractor.
5. Use **Clear session** to drop the in-page source and key. Reloading the queue does not restore source text. Stop the server with Ctrl+C.

## Data and controls

- `/health` and the HTML shell are public on loopback. `/extract`, `/review`, `/review/{job_id}`, `/metrics` and `/audit` require the `X-API-Key` header. The app refuses protected requests if the key is missing from its configuration. The key identifies a single operator, not an individual clinician.
- Submission accepts `text` (1–4,096 characters), optional `note_type` (`emergency`, `urgent_care`, `ward`, `referral`, `discharge`), human profile only. The server generates a distinct ID, even for repeated caller labels. Do not submit identifiers. Pattern checks cannot de-identify real records.
- SQLite at `artifacts/review-v2.sqlite` retains a source hash, extracted text spans and attributes, job metadata, decisions and audit events until removed. There is no full-note preview column. Spans can still be sensitive. The earlier `review.sqlite` may contain previews and is not imported or deleted. Protect this directory with OS permissions. Tests use temporary storage.
- Audit and state changes commit together. `/audit` returns the most recent 100 events. `/metrics` separates process counters from durable decision counts. These are not tamper-proof logs. Review history uses `limit` (1–100) and `offset`.
- Create `artifacts/KILL_SWITCH` to block subsequent extraction and review writes (503). Verify `/health` reports `stopped`; reads remain available. Investigate before removing the file. To rotate a generated key, stop the service and move the old key out of use before restarting. `CLINICAL_NLP_DATA` overrides the database and stop-file directory, not the launcher key path.

## Optional container

The container does not generate a key. Set `CLINICAL_NLP_API_KEY` in the host environment first, then run `docker build -t clinical-nlp-local .` and `docker run --rm -p 127.0.0.1:8088:8088 -e CLINICAL_NLP_API_KEY clinical-nlp-local`. Without a volume the database is disposable. Do not expose port 8088 externally.

## Publication

Only `site/` goes to GitHub Pages via `git subtree push --prefix=site origin gh-pages` after tests and a reviewed commit on `main`. It contains HTML, CSS and `.nojekyll`. No model weights, runtime files, upload form or API are served there.
