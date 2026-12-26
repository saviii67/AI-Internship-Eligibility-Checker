# AI Internship Eligibility Checker

**Task:** AI-SS-007 — Student Support / Rule Engine  
**Student:** GANGA K R (DAS016904)  
**Company:** Data Alcott Systems  
**Task brief:** [freeinternships.in — AI-SS-007](https://www.freeinternships.in/ai-data-science-internship/remote-ai-data-science-internship-eligibility-checker-ai-ss-007.php)

## Project overview

The AI Internship Eligibility Checker is a local web application that helps students understand how their profile aligns with five internship programs: AI & ML, Data Science, Full Stack, DevOps, and Cyber Security. A student supplies a CGPA, study year, domain, backlog count, skills, and optional experience. The site compares the profile against each program separately and shows detailed results, alternatives, and practical suggestions.

The rule engine is the decision authority. For each program it checks the minimum CGPA, minimum year, maximum backlogs, allowed domain, and the minimum of two matching required skills. All mandatory conditions must pass for eligibility. Experience is preferred but optional. Program requirements are held in JSON and can be safely managed from the website; a reset action restores the default definitions.

## Design and implementation

The application uses Flask for page handling and a JSON API. Pandas and NumPy create a reproducible 3,000-row synthetic dataset using seed 42. Shared feature engineering calculates profile values relative to the selected program, including skill-match count and accepted-domain match. Unknown domains are valid inputs and simply fail the appropriate program's domain rule; they are not sent through a fragile fixed label encoder.

A stratified train/test split and a limited cross-validated search train a Decision Tree. A Random Forest is trained on the same split for comparison. The app persists the model using joblib and trains automatically when no saved model exists. Results show the predicted class, confidence for that predicted class, and a disagreement warning when the model differs from the rules. Synthetic labels are produced from the rules themselves, so the displayed metrics do not establish real-world model performance.

The score is a separate, visible progress aid: CGPA 30%, year 20%, backlogs 15%, domain 15%, required skills 15%, and preferred experience 5%. The complete breakdown appears with the report. A high score cannot change the mandatory-rule outcome.

## Student experience and safeguards

The responsive interface includes Home, Check Eligibility, Results, Dashboard, Manage Programs, History, and About the Model. The form validates the student's numeric boundaries, supports years 1–5, and offers eligible and improvement-oriented sample profiles. Reports can be reviewed on screen, printed, or downloaded as TXT and JSON. Recommendations are ranked across all five programs, and each failed mandatory criterion has an improvement suggestion.

History and program configuration use local JSON files, avoiding a database or runtime external service. Browser POST forms use CSRF tokens, errors have friendly pages, and Flask debug mode is disabled. Local history is excluded from version control.

## Testing and limitations

Pytest covers rule boundaries, skill thresholds, scoring, input validation, unknown domains, custom program changes, history operations, report exports, API responses, and model inference/metrics. The interface exposes the synthetic-data caveat beside metrics and predictions. It is an educational decision-support project; it does not replace official application requirements or guarantee an internship.

## Conclusion

The project combines explainable program-specific rules with a carefully bounded ML comparison. Students can see which conditions they meet, compare alternative programs, and identify realistic next steps without confusing model output or a numeric score for the final eligibility decision.
