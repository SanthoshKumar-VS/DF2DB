from typing import Any, Dict, List


class DocumentationAgent:
    SUPPORTED_ACTIVITIES = [
        "Copy",
        "Lookup",
        "SetVariable",
        "IfCondition",
    ]

    def run(self, parsed_summary: Dict[str, Any]) -> Dict[str, Any]:
        unsupported = parsed_summary.get("unsupported_activities", [])

        assumptions: List[str] = [
            "This POC supports only a subset of ADF activities.",
            "Dataset and linked service resolution is simplified.",
            "Expressions are converted using rule-based mapping.",
            "Generated code is intended as a migration starter template, not a production-ready converter.",
        ]

        limitations: List[str] = [
            "Complex ADF expressions are not fully evaluated.",
            "Nested activities are supported only for If Condition branches in a simplified way.",
            "Mapping data flows, notebooks, foreach loops, and custom activities are ignored.",
            "Sink and source options are inferred from minimal metadata when possible.",
        ]

        migration_notes: List[str] = [
            "Review all file paths, table names, and Spark options before execution.",
            "Replace placeholder SQL and dataset references with environment-specific values.",
            "Add error handling, monitoring, and secret management for production use.",
        ]

        return {
            "pipeline_summary": {
                "pipeline_name": parsed_summary.get("pipeline_name"),
                "activity_count": parsed_summary.get("activity_count"),
                "activity_types": parsed_summary.get("activity_types"),
                "complexity": parsed_summary.get("complexity"),
            },
            "migration_notes": migration_notes,
            "supported_activities": self.SUPPORTED_ACTIVITIES,
            "unsupported_activities": unsupported,
            "assumptions": assumptions,
            "limitations": limitations,
        }