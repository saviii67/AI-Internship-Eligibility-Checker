"""Flask entry point for the AI Internship Eligibility Checker."""

import hmac
import json
import logging
import os
import secrets
from pathlib import Path

from flask import Flask, abort, flash, jsonify, redirect, render_template, request, send_file, session, url_for

from checker import history
from checker.model import load_bundle, predict, train_model
from checker.programs import get_program, load_programs, save_programs, validate_program
from checker.report import report_json, report_text
from checker.rules import evaluate

ROOT = Path(__file__).resolve().parent
DEFAULT_PROGRAMS_FILE = ROOT / "data" / "default_programs.json"
SKILL_CHOICES = sorted({
    "Python", "Machine Learning", "Statistics", "SQL", "Data Visualization",
    "JavaScript", "React", "Linux", "Docker", "AWS", "Network Security",
})
DOMAIN_CHOICES = sorted({
    "Computer Science", "Data Science", "AI", "Statistics", "IT",
    "Software Engineering", "Networking", "Cyber Security",
})


def create_app(test_config: dict | None = None) -> Flask:
    app = Flask(__name__)
    app.config.from_mapping(
        SECRET_KEY=secrets.token_hex(32),
        PROGRAMS_FILE=str(ROOT / "data" / "programs.json"),
        RULES_FILE=str(ROOT / "data" / "rules.json"),
        HISTORY_FILE=str(ROOT / "data" / "history.json"),
        MODEL_FILE=str(ROOT / "data" / "eligibility_model.joblib"),
        SYNTHETIC_DATA_FILE=str(ROOT / "data" / "synthetic_students.csv"),
        MAX_CONTENT_LENGTH=1024 * 1024,
        DEBUG=False,
        TESTING=False,
    )
    if test_config:
        app.config.update(test_config)
    Path(app.config["HISTORY_FILE"]).parent.mkdir(parents=True, exist_ok=True)

    def model_bundle() -> dict:
        model_path = Path(app.config["MODEL_FILE"])
        if not model_path.exists():
            metrics = train_model(load_programs(), Path(app.config["SYNTHETIC_DATA_FILE"]), model_path)
            logging.getLogger(__name__).info("Trained eligibility model: accuracy=%.3f", metrics["accuracy"])
        return load_bundle(model_path)

    @app.before_request
    def protect_form_posts():
        if request.method == "POST" and not request.path.startswith("/api/"):
            expected = session.get("_csrf_token", "")
            supplied = request.form.get("csrf_token", "")
            if not expected or not supplied or not hmac.compare_digest(expected, supplied):
                abort(400, description="Your form session expired. Reload the page and try again.")

    @app.context_processor
    def template_context():
        if "_csrf_token" not in session:
            session["_csrf_token"] = secrets.token_urlsafe(32)
        return {
            "csrf_token": session["_csrf_token"],
            "programs": load_programs(),
            "skill_choices": SKILL_CHOICES,
            "domain_choices": DOMAIN_CHOICES,
        }

    @app.get("/")
    def home():
        return render_template("home.html")

    @app.route("/check", methods=["GET", "POST"])
    def check_eligibility():
        errors: dict[str, str] = {}
        values = request.form if request.method == "POST" else {}
        if request.method == "POST":
            student, errors = validate_student(request.form)
            selected = get_program(request.form.get("program_id", ""))
            if selected is None:
                errors["program_id"] = "Choose one of the listed programs."
            if not errors and student and selected:
                all_programs = load_programs()
                bundle = model_bundle()
                results = []
                for program in all_programs:
                    result = evaluate(student, program)
                    result["model"] = predict(bundle, student, program)
                    result["disagreement"] = result["eligible"] != result["model"]["prediction"]
                    result["selected"] = program["id"] == selected["id"]
                    results.append(result)
                results.sort(key=lambda result: (
                    not result["eligible"], -result["score"]["score"]
                ))
                record = history.save_record({"student": student, "selected_program_id": selected["id"], "results": results})
                return redirect(url_for("results", record_id=record["id"]))
        return render_template("check.html", errors=errors, values=values)

    @app.get("/results/<record_id>")
    def results(record_id: str):
        record = history.get_record(record_id)
        if record is None:
            abort(404)
        return render_template("results.html", record=record)

    @app.get("/reports/<record_id>/<format_name>")
    def download_report(record_id: str, format_name: str):
        record = history.get_record(record_id)
        if record is None:
            abort(404)
        if format_name == "json":
            return app.response_class(report_json(record), mimetype="application/json",
                                      headers={"Content-Disposition": f'attachment; filename="eligibility-{record_id}.json"'})
        if format_name == "txt":
            return app.response_class(report_text(record), mimetype="text/plain; charset=utf-8",
                                      headers={"Content-Disposition": f'attachment; filename="eligibility-{record_id}.txt"'})
        abort(404)

    @app.get("/dashboard")
    def dashboard():
        bundle = model_bundle()
        records = history.all_records()
        latest = records[0] if records else None
        failures: dict[str, int] = {}
        if latest:
            for result in latest["results"]:
                for criterion in result["criteria"]:
                    if criterion["mandatory"] and not criterion["passed"]:
                        failures[criterion["name"]] = failures.get(criterion["name"], 0) + 1
        return render_template("dashboard.html", metrics=bundle["metrics"], latest=latest, failures=failures)

    @app.route("/programs", methods=["GET", "POST"])
    def manage_programs():
        current_programs = load_programs()
        if request.method == "POST":
            action = request.form.get("action", "")
            if action == "reset":
                save_programs(json.loads(DEFAULT_PROGRAMS_FILE.read_text(encoding="utf-8")))
                flash("Default programs restored.", "success")
                return redirect(url_for("manage_programs"))
            current_id = request.form.get("program_id") or None
            if action in {"add", "edit"}:
                if action == "edit" and not any(item["id"] == current_id for item in current_programs):
                    abort(404)
                candidate, errors = validate_program(request.form, current_programs, current_id if action == "edit" else None)
                if errors:
                    return render_template("programs.html", errors=errors, values=request.form,
                                           edit_id=current_id, show_form=True), 400
                assert candidate is not None
                if action == "edit":
                    current_programs = [candidate if item["id"] == current_id else item for item in current_programs]
                else:
                    current_programs.append(candidate)
                save_programs(current_programs)
                flash(f"{candidate['name']} {('updated' if action == 'edit' else 'added')}.", "success")
                return redirect(url_for("manage_programs"))
            if action == "delete":
                if not current_id or not any(item["id"] == current_id for item in current_programs):
                    abort(404)
                if len(current_programs) == 1:
                    flash("At least one program must remain available.", "success")
                    return redirect(url_for("manage_programs"))
                save_programs([item for item in current_programs if item["id"] != current_id])
                flash("Program deleted.", "success")
                return redirect(url_for("manage_programs"))
            abort(400, description="Unknown program action.")
        show_form = request.args.get("add") == "1"
        return render_template("programs.html", errors={}, values={}, edit_id=None, show_form=show_form)

    @app.route("/history", methods=["GET", "POST"])
    def history_page():
        if request.method == "POST":
            action = request.form.get("action")
            if action == "clear":
                history.clear_history()
                flash("Check history cleared.", "success")
            elif action == "delete":
                if not history.delete_record(request.form.get("record_id", "")):
                    abort(404)
                flash("Check removed from history.", "success")
            else:
                abort(400, description="Unknown history action.")
            return redirect(url_for("history_page"))
        query = request.args.get("q", "").strip().casefold()
        records = history.all_records()
        if query:
            records = [record for record in records if query in record["student"]["name"].casefold()
                       or any(query in result["program_name"].casefold() for result in record["results"])]
        return render_template("history.html", records=records, query=request.args.get("q", ""))

    @app.get("/about-model")
    def about_model():
        return render_template("about.html", metrics=model_bundle()["metrics"])

    @app.get("/api/programs")
    def api_programs():
        return jsonify({"programs": load_programs()})

    @app.get("/api/metrics")
    def api_metrics():
        return jsonify(model_bundle()["metrics"])

    @app.post("/api/check")
    def api_check():
        if not request.is_json:
            return jsonify({"error": "Send a JSON request with Content-Type: application/json."}), 415
        payload = request.get_json(silent=True)
        if not isinstance(payload, dict):
            return jsonify({"error": "Request body must be a JSON object."}), 400
        student, errors = validate_student(payload)
        program = get_program(str(payload.get("program_id", "")))
        if program is None:
            errors["program_id"] = "Choose one of the listed programs."
        if errors:
            return jsonify({"errors": errors}), 400
        assert student is not None and program is not None
        rule_result = evaluate(student, program)
        model_result = predict(model_bundle(), student, program)
        return jsonify({
            "rule_result": rule_result,
            "model_prediction": model_result,
            "disagreement": rule_result["eligible"] != model_result["prediction"],
            "decision_authority": "rules",
        })

    @app.errorhandler(400)
    def bad_request(error):
        return render_template("error.html", code=400, message=getattr(error, "description", "That request could not be completed.")), 400

    @app.errorhandler(404)
    def not_found(_error):
        return render_template("error.html", code=404, message="We couldn't find that page or report."), 404

    @app.errorhandler(413)
    def too_large(_error):
        return render_template("error.html", code=413, message="This request is larger than the allowed size."), 413

    @app.errorhandler(500)
    def server_error(_error):
        app.logger.exception("Unhandled application error")
        return render_template("error.html", code=500, message="Something went wrong. Please try again."), 500

    return app


def validate_student(values) -> tuple[dict | None, dict[str, str]]:
    errors: dict[str, str] = {}
    name = str(values.get("name", "")).strip()
    if not name or len(name) > 80:
        errors["name"] = "Enter your name using 1 to 80 characters."
    try:
        cgpa = float(values.get("cgpa", ""))
        if not 0 <= cgpa <= 10:
            raise ValueError
    except (TypeError, ValueError):
        cgpa = 0.0
        errors["cgpa"] = "CGPA must be a number from 0 to 10."
    try:
        year = int(values.get("year", ""))
        if not 1 <= year <= 5:
            raise ValueError
    except (TypeError, ValueError):
        year = 1
        errors["year"] = "Year of study must be a whole number from 1 to 5."
    try:
        backlogs = int(values.get("backlogs", ""))
        if backlogs < 0:
            raise ValueError
    except (TypeError, ValueError):
        backlogs = 0
        errors["backlogs"] = "Backlogs must be a whole number of 0 or more."
    domain = str(values.get("domain", "")).strip()
    if not domain or len(domain) > 80:
        errors["domain"] = "Enter a domain using 1 to 80 characters."
    skills = values.getlist("skills") if hasattr(values, "getlist") else values.get("skills", [])
    if not isinstance(skills, list):
        errors["skills"] = "Choose skills from the list."
        skills = []
    if any(not isinstance(skill, str) or skill not in SKILL_CHOICES for skill in skills):
        errors["skills"] = "Choose skills from the listed options."
    if len(skills) > len(SKILL_CHOICES):
        errors["skills"] = "Too many skills were selected."
    student = None if errors else {
        "name": name,
        "cgpa": cgpa,
        "year": year,
        "backlogs": backlogs,
        "domain": domain,
        "skills": list(dict.fromkeys(skills)),
        "has_experience": str(values.get("has_experience", "")).casefold() in {"yes", "true", "1", "on"},
    }
    return student, errors


app = create_app()

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=int(os.environ.get("PORT", "5000")), debug=False)
