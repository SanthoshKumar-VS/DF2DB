from typing import Dict

from app.generator.rules import PySparkRuleEngine
from app.models.pipeline import ParsedPipeline


class PySparkGeneratorAgent:
    def __init__(self) -> None:
        self.rule_engine = PySparkRuleEngine()

    def run(self, parsed: ParsedPipeline) -> Dict[str, str]:
        generated_code = self.rule_engine.generate(parsed)
        return {
            "generated_code": generated_code,
            "filename": f"{parsed.pipeline_name.lower()}_pyspark.py",
        }
