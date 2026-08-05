import json
from pathlib import Path

from app.agents.pyspark_generator import PySparkGeneratorAgent
from app.parser.adf_parser import ADFParser


def test_generator_produces_expected_pyspark_snippets():
    parser = ADFParser()
    generator = PySparkGeneratorAgent()

    sample_file = Path(__file__).resolve().parents[1] / "sample_json" / "customer_load.json"
    with sample_file.open("r", encoding="utf-8") as file_obj:
        payload = json.load(file_obj)

    parsed = parser.parse(payload)
    result = generator.run(parsed)
    code = result["generated_code"]

    assert "spark.sql" in code
    assert 'write.format("delta")' in code
    assert "if variables.get('load_flag') == 'Y':" in code
    assert "variables['status']" in code