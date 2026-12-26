# Explain it in plain English

## What this project does

The site helps a student compare their current study profile with internship program requirements. It checks each program separately and explains the result.

## How a result is decided

Each program lists its own minimum grade, minimum study year, maximum backlog count, accepted study domains, and required skills. The student needs at least two of the required skills. They must pass every mandatory check to be eligible. Work experience is a bonus preference only.

The eligibility score is a separate summary: grade contributes 30 points, year 20, backlog status 15, domain 15, skills 15, and experience up to 5. The score is not a pass mark. A failed mandatory rule still means “not eligible yet.”

## What the AI part does

The Decision Tree sees ten numeric features. Some describe the student's profile (CGPA, year, backlogs, and experience); others are calculated for the chosen program (skill match count, total required skills, accepted-domain match, and rule-threshold flags).

The training profiles are artificial. Their labels are made by applying the very same rules used by the site. The model is useful here as a learning comparison, not as evidence that it can predict real hiring decisions. The site shows a warning if the model and rules disagree. The rules remain in charge.

## How to show it

1. Start the website and open the Home page.
2. Open Check Eligibility and click both sample-profile buttons to show the one-click form fill.
3. Submit the stronger profile. Explain each rule result, the score details, a recommendation, and the model agreement or disagreement.
4. Submit the improvement profile. Point out an unknown domain and how it safely appears as a domain-rule failure instead of an application crash.
5. Open the Dashboard to show metrics, feature importance, and the synthetic-data caveat.
6. Open Programs to add or edit a program, then restore defaults. Open History to search and remove a saved check.
7. Download a TXT and JSON report and show the print action.

## Viva questions and short answers

**Why are rules the final authority?**  
The assignment is an eligibility checker. Explicit program criteria are explainable and should not be overridden by a model trained on artificial examples.

**Why use a Decision Tree?**  
It is a straightforward classifier for a small feature set and is easy to compare with a Random Forest. Its output remains advisory.

**What does skill match count mean?**  
It counts how many of the selected program's required skills appear in the student's selected skills. Two matches are required for eligibility.

**What happens for a new domain such as Mechanical Engineering?**  
It is accepted as text input and safely fails a program's domain rule when the program does not list it. There is no fixed domain encoder to crash.

**What does model confidence mean?**  
It is the model's probability for the class it predicted. It is not the student's probability of getting an internship.

**Why can't the reported accuracy prove the model is useful in real life?**  
Training labels are generated from the same rules, and the evaluation split also comes from synthetic profiles. It measures agreement with those rules in generated data only.

## Small changes you can make

- Edit a minimum CGPA, year, backlog limit, skill list, or domain using the Programs page.
- Add a new program using the existing skill/domain choices.
- Change the score weights in `data/rules.json`; keep the weights summing to 100 and update the README formula so the explanation stays accurate.
- Change the synthetic sample count or random seed in `checker/model.py`, retrain with `scripts/train.py --force`, and compare the metrics.
- Change page wording or colors in `templates/` and `static/style.css`.

After changing rules, rerun the tests. Be careful to keep the rules authoritative and preserve the warning about synthetic labels.
