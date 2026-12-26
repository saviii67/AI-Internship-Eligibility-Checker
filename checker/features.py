"""Numerical, program-relative features shared by training and inference."""

FEATURE_NAMES = [
    "cgpa",
    "year",
    "backlogs",
    "skill_match_count",
    "required_skill_count",
    "domain_match",
    "meets_min_cgpa",
    "meets_min_year",
    "meets_max_backlogs",
    "has_experience",
]


def build_features(student: dict, program: dict) -> dict[str, float]:
    skills = {str(skill).casefold() for skill in student.get("skills", [])}
    required = {skill.casefold() for skill in program["required_skills"]}
    matches = len(skills & required)
    return {
        "cgpa": float(student["cgpa"]),
        "year": float(student["year"]),
        "backlogs": float(student["backlogs"]),
        "skill_match_count": float(matches),
        "required_skill_count": float(len(required)),
        "domain_match": float(student["domain"].casefold() in {item.casefold() for item in program["domains"]}),
        "meets_min_cgpa": float(student["cgpa"] >= program["min_cgpa"]),
        "meets_min_year": float(student["year"] >= program["min_year"]),
        "meets_max_backlogs": float(student["backlogs"] <= program["max_backlogs"]),
        "has_experience": float(bool(student.get("has_experience"))),
    }


def feature_row(student: dict, program: dict) -> list[float]:
    features = build_features(student, program)
    return [features[name] for name in FEATURE_NAMES]
