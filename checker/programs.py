"""Safe JSON-backed program configuration and validation."""

import json
import re
from pathlib import Path

from flask import current_app


def _program_path() -> Path:
    return Path(current_app.config["PROGRAMS_FILE"])


def load_programs() -> list[dict]:
    with _program_path().open(encoding="utf-8") as file:
        return json.load(file)


def save_programs(programs: list[dict]) -> None:
    path = _program_path()
    temporary = path.with_suffix(".tmp")
    temporary.write_text(json.dumps(programs, indent=2) + "\n", encoding="utf-8")
    temporary.replace(path)


def get_program(program_id: str) -> dict | None:
    return next((program for program in load_programs() if program["id"] == program_id), None)


def validate_program(form_data: dict, existing: list[dict], current_id: str | None = None) -> tuple[dict | None, dict]:
    errors: dict[str, str] = {}
    name = str(form_data.get("name", "")).strip()
    description = str(form_data.get("description", "")).strip()
    raw_skills = form_data.getlist("required_skills") if hasattr(form_data, "getlist") else form_data.get("required_skills", [])
    raw_domains = form_data.getlist("domains") if hasattr(form_data, "getlist") else form_data.get("domains", [])
    required_skills = _string_list(raw_skills)
    domains = _string_list(raw_domains)
    try:
        min_cgpa = float(form_data.get("min_cgpa", ""))
        if not 0 <= min_cgpa <= 10:
            raise ValueError
    except (TypeError, ValueError):
        min_cgpa = 0
        errors["min_cgpa"] = "Minimum CGPA must be between 0 and 10."
    try:
        min_year = int(form_data.get("min_year", ""))
        if not 1 <= min_year <= 5:
            raise ValueError
    except (TypeError, ValueError):
        min_year = 1
        errors["min_year"] = "Minimum year must be between 1 and 5."
    try:
        max_backlogs = int(form_data.get("max_backlogs", ""))
        if max_backlogs < 0:
            raise ValueError
    except (TypeError, ValueError):
        max_backlogs = 0
        errors["max_backlogs"] = "Maximum backlogs must be zero or more."
    if not name or len(name) > 80:
        errors["name"] = "Enter a program name of 1 to 80 characters."
    if not description or len(description) > 240:
        errors["description"] = "Enter a description of 1 to 240 characters."
    if len(required_skills) < 2:
        errors["required_skills"] = "Add at least two required skills so the match rule can be met."
    if not domains:
        errors["domains"] = "Add at least one eligible domain."
    if not isinstance(raw_skills, list):
        errors["required_skills"] = "Choose skills from the list."
    if not isinstance(raw_domains, list):
        errors["domains"] = "Choose domains from the list."
    if len(required_skills) > 20 or len(domains) > 20:
        errors["required_skills"] = "Choose no more than 20 skills and 20 domains."

    program_id = current_id or re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")
    if not program_id:
        program_id = "custom-program"
    if any(item["id"] != current_id and item["id"] == program_id for item in existing):
        errors["name"] = "A program with this name already exists."

    if errors:
        return None, errors
    return {
        "id": program_id,
        "name": name,
        "description": description,
        "min_cgpa": min_cgpa,
        "min_year": min_year,
        "max_backlogs": max_backlogs,
        "required_skills": required_skills,
        "domains": domains,
    }, {}


def _string_list(value: object) -> list[str]:
    if not isinstance(value, list):
        return []
    return list(dict.fromkeys(item.strip() for item in value if isinstance(item, str) and item.strip()))
