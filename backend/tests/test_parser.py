import json
from pathlib import Path

from app.parser.adf_parser import ADFParser


def test_parser_extracts_pipeline_metadata():
    parser = ADFParser()
    sample_file = Path(__file__).resolve().parents[1] / "sample_json" / "customer_load.json"

    with sample_file.open("r", encoding="utf-8") as file_obj:
        payload = json.load(file_obj)

    parsed = parser.parse(payload)

    assert parsed.pipeline_name == "Customer_Load"
    assert len(parsed.activities) == 3
    assert parsed.parameters["source_file"]["defaultValue"] == "customer.csv"
    assert parsed.variables["load_flag"]["defaultValue"] == "Y"