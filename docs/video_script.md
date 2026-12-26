# Three-minute demonstration script

**Target length:** about 3 minutes

**0:00–0:20 — Introduction**  
“Hi, I’m Ganga K R, student code DAS016904. This is my AI Internship Eligibility Checker for task AI-SS-007. The goal is to show students where their profile fits and what they can improve. The important design choice is that program rules—not a machine-learning score—make the final decision.”

**0:20–0:55 — Profile and validation**  
“On Check Eligibility, I choose the program I want to feature and enter my CGPA, year, domain, backlogs, and skills. The form supports years one through five and accepts a domain that is not in the suggestion list. I can use either sample profile to fill the form in one click. The first is a stronger profile; the second has some requirements to work toward. Experience is optional and preferred, not a blocker.”

**0:55–1:30 — Rule checking and recommendations**  
“I’ll submit the example. The selected program and all four alternatives are evaluated independently. Every card shows pass or fail reasons for CGPA, study year, backlogs, accepted domain, and required-skill matches. At least two required skills must match. The recommendation list places eligible programs first and then considers the student's score. Failed criteria include suggestions, such as which area to revisit. Here is the score breakdown: it is weighted across CGPA, year, backlog status, domain, skills, and optional experience. Even a high score never overrides a failed mandatory rule.”

**1:30–2:10 — Feature engineering and model prediction**  
“The classifier uses ten numeric features. Besides CGPA, year, and backlogs, it includes the skill-match count and required-skill count for this particular program, domain match, threshold flags, and experience. Those features are recalculated for each program, so one student's skill set can compare differently across programs. The synthetic training data uses seed 42 and includes year five. A limited search trains a Decision Tree, and a Random Forest is included as a comparison.”

**2:10–2:35 — Honest model limits**  
“The model prediction and confidence in its predicted class are shown as advisory information. If they disagree with the rules, the report flags that disagreement, and the rule result remains final. These labels are synthetic and generated from the same rules, so the accuracy describes agreement on held-out synthetic rows—not real-world performance or internship success.”

**2:35–3:00 — Dashboard, report, and close**  
“The Dashboard summarizes the latest profile, model metrics, and feature importance. The report can be printed or downloaded as text or JSON. History is stored in a local JSON file and can be searched or cleared. Programs can also be edited safely through the validated form and reset to the defaults. This gives students a transparent starting point and a clear next step.”
