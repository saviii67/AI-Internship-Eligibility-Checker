import json
import shutil
from pathlib import Path

import pytest

from app import ROOT, create_app
from checker.model import train_model

@pytest.fixture
def application(tmp_path):
    programs_file = tmp_path / "programs.json"
    shutil.copyfile(ROOT / "data" / "default_programs.json", programs_file)
    rules_file = tmp_path / "rules.json"
    shutil.copyfile(ROOT / "data" / "rules.json", rules_file)
    model_path = tmp_path / "model.joblib"
    data_path = tmp_path / "students.csv"
    programs = json.loads((ROOT / "data" / "programs.json").read_text(encoding="utf-8"))
    train_model(programs, data_path, model_path)
    app = create_app({
        "TESTING": True,
        "SECRET_KEY": "test-key-not-for-production",
        "PROGRAMS_FILE": str(programs_file),
        "RULES_FILE": str(rules_file),
        "HISTORY_FILE": str(tmp_path / "history.json"),
        "MODEL_FILE": str(model_path),
        "SYNTHETIC_DATA_FILE": str(data_path),
    })
    app.config["TEST_PROGRAMS_FILE"] = programs_file
    with app.test_client() as client:
        client.get("/")
        yield app, client


@pytest.fixture
def defaults():
    return json.loads((ROOT / "data" / "default_programs.json").read_text(encoding="utf-8"))
