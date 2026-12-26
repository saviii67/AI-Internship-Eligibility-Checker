"""Portable TXT and JSON report exports."""

import json


def report_payload(record: dict) -> dict:
    return {
        "report_id": record["id"],
        "created_at": record["created_at"],
        "student": record["student"],
        "results": record["results"],
        "model_note": "The rule engine makes the final decision. Model predictions are advisory.",
    }


def report_text(record: dict) -> str:
    payload = report_payload(record)
    lines = [
        "AI Internship Eligibility Checker",
        f"Report: {payload['report_id']}",
        f"Created: {payload['created_at']}",
        "",
        f"Student: {payload['student']['name']}",
        f"Domain: {payload['student']['domain']} | CGPA: {payload['student']['cgpa']:.1f} | Year: {payload['student']['year']}",
        "",
    ]
    for result in payload["results"]:
        lines += [
            f"{result['program_name']}: {'ELIGIBLE' if result['eligible'] else 'NOT ELIGIBLE'} | score {result['score']['score']}/100",
            *[f"  {'PASS' if item['passed'] else 'FAIL'} - {item['name']}: {item['reason']}" for item in result["criteria"]],
            "",
        ]
    lines.append(payload["model_note"])
    return "\n".join(lines)


def report_json(record: dict) -> str:
    return json.dumps(report_payload(record), indent=2, ensure_ascii=False)
