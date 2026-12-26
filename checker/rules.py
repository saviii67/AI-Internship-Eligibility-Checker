"""Program-specific rules are the sole authority for eligibility."""

from checker.features import build_features
from checker.scoring import score_student
from checker.suggestions import suggestions_for


def evaluate(student: dict, program: dict) -> dict:
    features = build_features(student, program)
    matches = int(features["skill_match_count"])
    criteria = [
        _criterion("Minimum CGPA", student["cgpa"] >= program["min_cgpa"], True,
                   f"{student['cgpa']:.1f} / 10; at least {program['min_cgpa']:.1f} required."),
        _criterion("Minimum study year", student["year"] >= program["min_year"], True,
                   f"Year {student['year']}; year {program['min_year']} or later required."),
        _criterion("Maximum backlogs", student["backlogs"] <= program["max_backlogs"], True,
                   f"{student['backlogs']} backlogs; no more than {program['max_backlogs']} allowed."),
        _criterion("Eligible domain", bool(features["domain_match"]), True,
                   f"{student['domain']} {'is' if features['domain_match'] else 'is not'} an accepted domain."),
        _criterion("Required skills", matches >= 2, True,
                   f"{matches} of {len(program['required_skills'])} required skills match; at least 2 needed."),
        _criterion("Preferred experience", bool(student.get("has_experience")), False,
                   "Experience is preferred but not required." if not student.get("has_experience")
                   else "Related experience noted; this is preferred, not required."),
    ]
    result = {
        "program_id": program["id"],
        "program_name": program["name"],
        "eligible": all(item["passed"] for item in criteria if item["mandatory"]),
        "criteria": criteria,
        "score": score_student(student, program),
    }
    result["suggestions"] = suggestions_for(result)
    return result


def _criterion(name: str, passed: bool, mandatory: bool, reason: str) -> dict:
    return {"name": name, "passed": passed, "mandatory": mandatory, "reason": reason}
