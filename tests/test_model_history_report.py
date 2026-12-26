import json

from checker.history import all_records, delete_record, save_record
from checker.model import make_dataset, predict
from checker.report import report_json, report_text


def test_dataset_is_seeded_and_has_more_than_two_thousand_rows(defaults):
    first = make_dataset(defaults, 2200)
    second = make_dataset(defaults, 2200)
    assert len(first) == 2200
    assert first.equals(second)
    assert {"eligible", "skill_match_count", "domain_match", "year"} <= set(first.columns)
    assert first["year"].max() == 5


def test_trained_prediction_uses_probability_for_predicted_class(application, defaults):
    app, _client = application
    from checker.model import load_bundle

    bundle = load_bundle(app.config["MODEL_FILE"])
    result = predict(bundle, {
        "name": "Unknown Domain", "cgpa": 9.0, "year": 5, "backlogs": 0,
        "domain": "Mechanical Engineering", "skills": ["Python", "Machine Learning"],
        "has_experience": False,
    }, defaults[0])
    assert result["predicted_label"] in {"eligible", "not_eligible"}
    assert 0 <= result["confidence"] <= 1
    assert isinstance(bundle["metrics"]["confusion_matrix"], list)
    assert bundle["metrics"]["classification_report"]
    assert bundle["metrics"]["feature_importance"]
    assert "not real-world" in bundle["metrics"]["labels_note"]


def test_history_json_crud_and_report_exports(application):
    app, _client = application
    with app.app_context():
        record = save_record({
            "student": {"name": "Test", "domain": "IT", "cgpa": 8, "year": 2},
            "results": [],
        })
        assert all_records()[0]["id"] == record["id"]
        assert json.loads(report_json(record))["report_id"] == record["id"]
        assert "AI Internship Eligibility Checker" in report_text(record)
        assert delete_record(record["id"]) is True
        assert all_records() == []
