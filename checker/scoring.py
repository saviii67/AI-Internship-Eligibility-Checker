"""Transparent score breakdown; score never decides eligibility."""

import json
from pathlib import Path

from flask import current_app, has_app_context

from checker.features import build_features


def scoring_weights() -> dict:
    rules_path = (
        Path(current_app.config["RULES_FILE"])
        if has_app_context()
        else Path(__file__).resolve().parents[1] / "data" / "rules.json"
    )
    with rules_path.open(encoding="utf-8") as file:
        return json.load(file)["scoring_weights"]


def score_student(student: dict, program: dict) -> dict:
    weights = scoring_weights()
    features = build_features(student, program)
    matches = int(features["skill_match_count"])
    points = {
        "CGPA": round(weights["cgpa"] * student["cgpa"] / 10, 2),
        "Year of study": round(weights["year"] * min(student["year"] / program["min_year"], 1), 2),
        "Backlogs": float(weights["backlogs"]) if features["meets_max_backlogs"] else 0.0,
        "Domain": float(weights["domain"]) if features["domain_match"] else 0.0,
        "Required skills": round(weights["skills"] * min(matches / len(program["required_skills"]), 1), 2),
        "Preferred experience": float(weights["experience"]) if student.get("has_experience") else 0.0,
    }
    return {
        "score": round(sum(points.values())),
        "breakdown": [{"criterion": name, "points": value, "weight": weights_key} for (name, value), weights_key in zip(
            points.items(), weights.values(), strict=True
        )],
        "formula": "CGPA 30% + year 20% + backlogs 15% + domain 15% + skills 15% + preferred experience 5%.",
    }
