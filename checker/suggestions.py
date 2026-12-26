"""Actionable advice for unmet program rules."""


def suggestions_for(result: dict) -> list[str]:
    advice = {
        "Minimum CGPA": "Build a steady study plan and check your institution's grade-improvement options before applying.",
        "Minimum study year": "Recheck eligibility after you reach the program's minimum study year.",
        "Maximum backlogs": "Clear outstanding backlogs and confirm the current count with your academic office.",
        "Eligible domain": "Explore an eligible degree domain, or choose another program that accepts your domain.",
        "Required skills": "Practice the missing program skills; the rule requires at least two matching skills.",
    }
    suggestions = []
    for criterion in result["criteria"]:
        if criterion["mandatory"] and not criterion["passed"]:
            suggestions.append(advice[criterion["name"]])
    return suggestions
