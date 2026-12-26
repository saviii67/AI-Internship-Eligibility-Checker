# AI Internship Eligibility Checker

**Task ID:** AI-SS-007 · Student Support / Rule Engine  
**Student:** GANGA K R · **Student code:** DAS016904  
**Company:** Data Alcott Systems  
**Task brief:** [AI Internship Eligibility Checker — AI-SS-007](https://www.freeinternships.in/ai-data-science-internship/remote-ai-data-science-internship-eligibility-checker-ai-ss-007.php)

A local, responsive Flask website that checks a student profile against five internship programs, explains every criterion, suggests useful next steps, and compares the deterministic rule result with a small synthetic-data classifier. **Program rules make the final eligibility decision; neither the model nor the score can override a failed mandatory rule.**

## Features

- Validated student profile form, two one-click sample profiles, year 1–5 support, and safe handling of unknown domains.
- Five configurable program rules: CGPA, year, backlog maximum, accepted domains, and at least two matching required skills.
- Pass/fail reason for every rule, optional preferred experience, a 0–100 score breakdown, and suggestions for failed requirements.
- Ranked recommendations across all programs, per-program Decision Tree comparison, predicted-class confidence, and disagreement flags.
- Dashboard with eligibility results, score bars, common gaps, Decision Tree and Random Forest metrics, and feature importance.
- JSON-backed custom program add/edit/delete/reset, searchable and deletable local history, and clear-history action.
- On-screen report, TXT and JSON downloads, print-friendly layout, and JSON API.
- CSRF protection for browser form submissions; debug mode is off. No external service is needed to run the application.

## Architecture

```text
app.py                 Flask routes, validation, CSRF, API and page composition
checker/rules.py       Program-specific final eligibility decisions
checker/scoring.py     Transparent score and per-component explanation
checker/features.py    Shared program-relative training/inference features
checker/model.py       Seeded synthetic data, training, metrics and prediction
checker/programs.py    Validated JSON program CRUD
checker/history.py     Local JSON report history
checker/report.py      TXT and JSON exports
data/programs.json     Editable program definitions
data/default_programs.json  Immutable reset-to-default definitions
data/rules.json        Score weights and minimum skill-match count
data/synthetic_students.csv  3,000 seeded, rule-generated training profiles
scripts/train.py       Reproducible model and dataset generation
templates/             Accessible pages and report views
static/                Responsive styling and small local interactions
tests/                 Rule, score, validation, persistence, API and model tests
```

## Setup and run

Python 3.12 is required. From the project directory:

```sh
./setup_and_run.sh
```

On Windows, run `setup_and_run.bat`. Each script creates `.venv` only when missing, installs pinned dependencies, generates the model/data if missing, then starts Flask with debug disabled. Open **http://127.0.0.1:5000**. Stop the local server with Ctrl+C.

To run checks or retrain:

```sh
.venv/bin/python -m pytest
.venv/bin/python scripts/train.py --force
```

The equivalent Windows Python path is `.venv\Scripts\python.exe`.

## Usage

1. Choose **Check eligibility**, select a program to feature first, and enter your study profile.
2. Select your current skills; related experience is optional and preferred only.
3. Review the selected program and ranked comparisons. Each card shows rule outcomes, suggestions, a transparent score, and the advisory model prediction.
4. Download the TXT/JSON report or use the print-friendly view. Saved checks can be searched and removed from **History**.
5. Customize program requirements through **Programs**; **Reset to defaults** restores the five original definitions.

History is written to `data/history.json` and is ignored by Git. This is a local student project, not a production multi-user service; do not enter sensitive personal data.

## JSON API

All API responses use JSON. Browser forms are CSRF-protected; API clients send a JSON body and do not use browser session cookies.

| Method and path | Purpose |
|---|---|
| `GET /api/programs` | Return the active program definitions and requirements. |
| `GET /api/metrics` | Return model metrics, feature importance, and synthetic-label caveat. |
| `POST /api/check` | Validate a profile and return rule result, model prediction, disagreement, and decision authority. |

Example:

```sh
curl -s http://127.0.0.1:5000/api/check \
  -H 'Content-Type: application/json' \
  -d '{"program_id":"ai-ml","name":"Sample","cgpa":8.1,"year":3,"backlogs":0,"domain":"Computer Science","skills":["Python","Statistics"]}'
```

The check payload accepts `program_id`, `name`, `cgpa` (0–10), `year` (1–5), `backlogs` (0+), `domain`, `skills` (array of listed skills), and optional `has_experience` (boolean). Invalid fields return HTTP 400 with field-specific `errors`; non-JSON requests return 415.

## Score formula

The score is an explanation aid, not an eligibility decision:

| Component | Weight | Points |
|---|---:|---|
| CGPA | 30 | `30 × CGPA / 10` |
| Year | 20 | `20 × min(student year / program minimum year, 1)` |
| Backlogs | 15 | Full 15 if at or under the program maximum, otherwise 0 |
| Domain | 15 | Full 15 for an accepted domain, otherwise 0 |
| Skills | 15 | `15 × min(matching required skills / required skills, 1)` |
| Preferred experience | 5 | Full 5 when related experience is reported, otherwise 0 |

Values are rounded to the nearest whole score for display; the breakdown preserves component points. Regardless of score, **all mandatory program rules must pass**.

## Model limits

The project creates 3,000 deterministic synthetic student profiles (seed 42). Labels are generated from the same five eligibility rules. Numeric feature engineering includes CGPA, year, backlog count, selected-program skill match, required-skill count, domain match, threshold flags, and experience. Categorical match/threshold values are binary-encoded; this avoids a fixed domain label encoder. A stratified train/test split and a limited cross-validated Decision Tree search are used, with a Random Forest comparison. Accuracy, classification report, confusion matrix, and feature importance are available on the dashboard. The serialized model and metrics are stored in `data/eligibility_model.joblib`; the app trains automatically if that file is missing.

Because the labels are synthetic and rule-generated, measured accuracy means agreement with those rules on a held-out synthetic set. **It does not show real-world performance, fairness, internship success, or hiring outcomes.** Prediction confidence is confidence in the predicted class, not a student's chance of success. The configured rules remain authoritative.

## Project documents

- [Browser screenshots](screenshots/) include Home, profile form, results, dashboard, program management, custom-program form, history, and model details.
- [Project report](docs/project_report.md) and [editable Word report](docs/project_report.docx)
- [Three-minute demo script](docs/video_script.md)
- [Blog draft](docs/blog_draft.md)
- [Plain-English explanation and viva prep](docs/EXPLAIN.md)
