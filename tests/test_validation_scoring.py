from app import validate_student
from checker.rules import evaluate


def test_valid_profile_includes_year_five_and_unknown_domain():
    student, errors = validate_student({
        "name": "Taylor",
        "cgpa": "8.5",
        "year": "5",
        "backlogs": "0",
        "domain": "Mechanical Engineering",
        "skills": ["Python"],
        "has_experience": "yes",
    })
    assert errors == {}
    assert student["year"] == 5
    assert student["domain"] == "Mechanical Engineering"


def test_student_validation_reports_all_invalid_numeric_inputs():
    student, errors = validate_student({
        "name": "",
        "cgpa": "10.1",
        "year": "6",
        "backlogs": "-1",
        "domain": "",
        "skills": ["Not a skill"],
    })
    assert student is None
    assert {"name", "cgpa", "year", "backlogs", "domain", "skills"} <= errors.keys()


def test_student_validation_accepts_numeric_boundaries():
    for cgpa in ("0", "10"):
        for year in ("1", "5"):
            student, errors = validate_student({
                "name": "A", "cgpa": cgpa, "year": year,
                "backlogs": "0", "domain": "Unknown", "skills": [],
            })
            assert errors == {}
            assert student is not None


def test_score_breakdown_is_weighted_and_bounded(defaults):
    program = defaults[0]
    student = {
        "name": "A", "cgpa": 10, "year": 5, "backlogs": 0,
        "domain": program["domains"][0], "skills": program["required_skills"],
        "has_experience": True,
    }
    result = evaluate(student, program)
    breakdown = result["score"]["breakdown"]
    assert result["score"]["score"] == 100
    assert sum(item["weight"] for item in breakdown) == 100
    assert sum(item["points"] for item in breakdown) == 100
    assert "experience 5%" in result["score"]["formula"].lower()


def test_failed_rule_has_improvement_suggestion(defaults):
    student = {
        "name": "A", "cgpa": 6, "year": 1, "backlogs": 5,
        "domain": "Mechanical Engineering", "skills": [],
        "has_experience": False,
    }
    result = evaluate(student, defaults[0])
    assert len(result["suggestions"]) == 5
    assert all(isinstance(suggestion, str) and suggestion for suggestion in result["suggestions"])
