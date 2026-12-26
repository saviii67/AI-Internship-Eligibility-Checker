import json


def csrf(client):
    with client.session_transaction() as session:
        return session["_csrf_token"]


def valid_form(**changes):
    payload = {
        "csrf_token": "",
        "program_id": "ai-ml",
        "name": "Asha Sample",
        "domain": "Computer Science",
        "cgpa": "8.2",
        "year": "3",
        "backlogs": "0",
        "skills": ["Python", "Machine Learning"],
        "has_experience": "yes",
    }
    payload.update(changes)
    return payload


def test_all_main_pages_render(application):
    _app, client = application
    favicon = client.get("/static/favicon.svg")
    assert favicon.status_code == 200
    assert b"<svg" in favicon.data
    for path in ["/", "/check", "/dashboard", "/programs", "/history", "/about-model"]:
        response = client.get(path)
        assert response.status_code == 200, path
    assert client.get("/not-a-page").status_code == 404


def test_csrf_rejects_missing_token(application):
    _app, client = application
    response = client.post("/history", data={"action": "clear"})
    assert response.status_code == 400


def test_check_flow_and_rule_generated_recommendations(application):
    _app, client = application
    response = client.post("/check", data=valid_form(csrf_token=csrf(client)), follow_redirects=False)
    assert response.status_code == 302
    report = client.get(response.headers["Location"])
    assert report.status_code == 200
    assert b"Rules decide eligibility" in report.data
    assert b"Advisory model" in report.data
    assert report.data.count(b"Rule-by-rule result") == 5


def test_invalid_profile_renders_clear_field_errors(application):
    _app, client = application
    response = client.post("/check", data=valid_form(
        csrf_token=csrf(client), cgpa="11", year="0", backlogs="-1"
    ))
    assert response.status_code == 200
    assert b"CGPA must be a number from 0 to 10." in response.data
    assert b"Year of study must be a whole number from 1 to 5." in response.data
    assert b"Backlogs must be a whole number of 0 or more." in response.data


def test_unknown_domain_and_year_five_do_not_crash_submission(application):
    _app, client = application
    response = client.post("/check", data=valid_form(
        csrf_token=csrf(client), year="5", domain="Mechanical Engineering"
    ), follow_redirects=True)
    assert response.status_code == 200
    assert b"Mechanical Engineering" in response.data
    assert b"Confidence in predicted class" in response.data


def test_exports_are_valid_and_print_action_present(application):
    _app, client = application
    post = client.post("/check", data=valid_form(csrf_token=csrf(client)), follow_redirects=False)
    record_path = post.headers["Location"]
    record_id = record_path.rsplit("/", 1)[-1]
    txt = client.get(f"/reports/{record_id}/txt")
    assert txt.status_code == 200
    assert b"AI Internship Eligibility Checker" in txt.data
    assert "attachment" in txt.headers["Content-Disposition"]
    response = client.get(f"/reports/{record_id}/json")
    assert response.status_code == 200
    payload = json.loads(response.data)
    assert payload["results"][0]["criteria"]
    assert "rule engine" in payload["model_note"].lower()
    assert b"Print report" in client.get(record_path).data


def test_api_endpoints_and_validation(application):
    _app, client = application
    programs = client.get("/api/programs")
    assert programs.status_code == 200
    assert len(programs.json["programs"]) == 5
    metrics = client.get("/api/metrics")
    assert metrics.json["rows"] >= 2000
    dashboard = client.get("/dashboard")
    assert b"Decision Tree classification report" in dashboard.data
    assert b"Confusion matrix" in dashboard.data
    response = client.post("/api/check", json={
        "program_id": "ai-ml", "name": "API Student", "cgpa": 7.0, "year": 5,
        "backlogs": 0, "domain": "Mechanical Engineering", "skills": ["Python", "Machine Learning"],
    })
    assert response.status_code == 200
    assert response.json["decision_authority"] == "rules"
    assert response.json["rule_result"]["eligible"] is False
    assert response.json["model_prediction"]["predicted_label"] in {"eligible", "not_eligible"}
    assert 0 <= response.json["model_prediction"]["confidence"] <= 1
    assert client.post("/api/check", data="{}", content_type="text/plain").status_code == 415
    assert client.post("/api/check", json={"program_id": "missing"}).status_code == 400


def test_programs_add_edit_delete_and_reset(application):
    app, client = application
    token = csrf(client)
    add = {
        "csrf_token": token, "action": "add", "name": "Cloud Support",
        "description": "A safe custom program", "min_cgpa": "6.2", "min_year": "1",
        "max_backlogs": "2", "required_skills": ["Python", "Linux"],
        "domains": ["Computer Science"],
    }
    assert client.post("/programs", data=add).status_code == 302
    programs_path = app.config["TEST_PROGRAMS_FILE"]
    programs = json.loads(programs_path.read_text(encoding="utf-8"))
    custom = next(program for program in programs if program["name"] == "Cloud Support")
    edit = {**add, "action": "edit", "program_id": custom["id"], "name": "Cloud Operations"}
    assert client.post("/programs", data=edit).status_code == 302
    programs = json.loads(programs_path.read_text(encoding="utf-8"))
    assert any(program["name"] == "Cloud Operations" for program in programs)
    assert client.post("/programs", data={"csrf_token": token, "action": "reset"}).status_code == 302
    programs = json.loads(programs_path.read_text(encoding="utf-8"))
    assert len(programs) == 5
    assert not any(program["name"] == "Cloud Operations" for program in programs)
    assert client.post("/programs", data=add).status_code == 302
    programs = json.loads(programs_path.read_text(encoding="utf-8"))
    custom = next(program for program in programs if program["name"] == "Cloud Support")
    delete = {"csrf_token": token, "action": "delete", "program_id": custom["id"]}
    assert client.post("/programs", data=delete).status_code == 302
    assert len(json.loads(programs_path.read_text(encoding="utf-8"))) == 5
    assert client.get("/programs?add=1").status_code == 200
    assert client.post("/programs", data={**add, "min_year": "6"}).status_code == 400
    assert client.post("/programs", data={"csrf_token": token, "action": "reset"}).status_code == 302


def test_history_search_view_delete_clear(application):
    _app, client = application
    post = client.post("/check", data=valid_form(csrf_token=csrf(client)), follow_redirects=False)
    response = client.get("/history?q=asha")
    assert response.status_code == 200
    assert b"Asha Sample" in response.data
    record_id = post.headers["Location"].rsplit("/", 1)[-1]
    assert client.get(post.headers["Location"]).status_code == 200
    assert client.post("/history", data={
        "csrf_token": csrf(client), "action": "delete", "record_id": record_id,
    }).status_code == 302
    assert b"No checks saved yet" in client.get("/history").data
    client.post("/check", data=valid_form(csrf_token=csrf(client)), follow_redirects=False)
    assert client.post("/history", data={"csrf_token": csrf(client), "action": "clear"}).status_code == 302
    assert b"No checks saved yet" in client.get("/history").data
