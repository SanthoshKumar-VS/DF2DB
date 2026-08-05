from typing import Any, Dict

from app.parser.adf_parser import ADFParser


class JsonReaderAgent:
    def __init__(self) -> None:
        self.parser = ADFParser()

    def run(self, pipeline_json: Dict[str, Any]) -> Dict[str, Any]:
        return self.parser.parse(pipeline_json)