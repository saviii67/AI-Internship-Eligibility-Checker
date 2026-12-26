#!/usr/bin/env python3
"""Create a seeded synthetic dataset and train the rule-generated advisory models."""

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from checker.model import train_model


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--force", action="store_true", help="Regenerate the CSV and train again.")
    args = parser.parse_args()
    model_path = ROOT / "data" / "eligibility_model.joblib"
    data_path = ROOT / "data" / "synthetic_students.csv"
    if model_path.exists() and data_path.exists() and not args.force:
        print(f"Model and {data_path.name} already exist; use --force to retrain.")
        return
    programs = json.loads((ROOT / "data" / "programs.json").read_text(encoding="utf-8"))
    metrics = train_model(programs, data_path, model_path)
    print(f"Trained on {metrics['rows']} synthetic rows; decision-tree accuracy={metrics['accuracy']:.3f}.")
    print(metrics["labels_note"])


if __name__ == "__main__":
    main()
