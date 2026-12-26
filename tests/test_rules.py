import pytest

from checker.rules import evaluate


def profile(**changes):
    student = {
        "name": "Test Student",
        "cgpa": 7.0,
        "year": 2,
        "backlogs": 2,
        "domain": "Computer Science",
        "skills": ["Python", "Machine Learning"],
        "has_experience": False,
    }
    student.update(changes)
    return student


def test_ai_ml_exact_minimum_boundaries_pass(defaults):
    result = evaluate(profile(), defaults[0])
    assert result["eligible"] is True
    assert all(item["passed"] for item in result["criteria"] if item["mandatory"])
    assert result["criteria"][-1]["mandatory"] is False


@pytest.mark.parametrize("program_index,field,value,expected", [
    (0, "cgpa", 6.99, False),
    (1, "cgpa", 6.5, True),
    (2, "year", 1, True),
    (2, "backlogs", 4, True),
    (2, "backlogs", 5, False),
    (3, "year", 1, False),
    (4, "backlogs", 2, True),
    (4, "backlogs", 3, False),
])
def test_program_requirement_boundaries(defaults, program_index, field, value, expected):
    program = defaults[program_index]
    student = profile(**{field: value, "skills": program["required_skills"][:2], "domain": program["domains"][0]})
    result = evaluate(student, program)
    named_criterion = {
        "cgpa": "Minimum CGPA",
        "year": "Minimum study year",
        "backlogs": "Maximum backlogs",
    }[field]
    assert next(item for item in result["criteria"] if item["name"] == named_criterion)["passed"] is expected


@pytest.mark.parametrize("skills,expected", [
    (["Python", "Machine Learning"], True),
    (["Python"], False),
    ([], False),
])
def test_skill_floor_is_two(defaults, skills, expected):
    result = evaluate(profile(skills=skills), defaults[0])
    assert next(item for item in result["criteria"] if item["name"] == "Required skills")["passed"] is expected


def test_unknown_domain_is_a_rule_failure_not_an_exception(defaults):
    result = evaluate(profile(domain="Mechanical Engineering"), defaults[0])
    assert result["eligible"] is False
    domain = next(item for item in result["criteria"] if item["name"] == "Eligible domain")
    assert domain["passed"] is False
    assert "Mechanical Engineering" in domain["reason"]


def test_optional_experience_never_blocks_eligibility(defaults):
    with_experience = evaluate(profile(has_experience=True), defaults[0])
    without_experience = evaluate(profile(has_experience=False), defaults[0])
    assert with_experience["eligible"] is without_experience["eligible"] is True
    assert with_experience["score"]["score"] == without_experience["score"]["score"] + 5


def test_rule_decision_is_independent_of_high_score(defaults):
    result = evaluate(profile(cgpa=10, year=5, backlogs=3, has_experience=True), defaults[0])
    assert result["score"]["score"] >= 80
    assert result["eligible"] is False
    assert any(not item["passed"] and item["mandatory"] for item in result["criteria"])
