# AI Internship Eligibility Checker DAS016904

**Category:** Task Submit

Choosing an internship program can feel difficult when the requirements are spread across different criteria. I built the AI Internship Eligibility Checker to make those requirements easier to understand.

The website compares a student's CGPA, year of study, backlogs, domain, and skills with five programs: AI & ML, Data Science, Full Stack, DevOps, and Cyber Security. Each program has its own rules. A student needs to meet every mandatory criterion, including at least two of that program's required skills. Experience is preferred, but never required.

The result explains every pass and fail, suggests improvements, and ranks alternatives across the programs. A weighted score gives students a progress snapshot, but it does not decide eligibility. The rule engine does.

I also trained a Decision Tree and a Random Forest on 3,000 synthetic profiles. The model's prediction is shown as a comparison, and disagreements are clearly flagged. Because the labels are generated from the rules, the metrics describe agreement with those rules in synthetic data; they are not evidence of real-world internship outcomes.

The project uses Flask, pandas, NumPy, scikit-learn, joblib, and JSON files. It includes a dashboard, customizable program requirements, history, and downloadable reports.

**GitHub:** [Add repository link after publication]  
**YouTube:** [Add demo video link after recording]
