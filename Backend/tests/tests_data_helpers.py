import json
from pathlib import Path


def filesure_fixture(name):
    path = Path(__file__).parent / "data" / "filesure" / f"{name}.json"
    return json.loads(path.read_text(encoding="utf-8"))
