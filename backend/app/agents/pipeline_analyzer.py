from typing import Any, Dict, List

from app.models.pipeline import ParsedPipeline


class PipelineAnalyzerAgent:
    SUPPORTED_ACTIVITIES = {
        "Copy",
        "Lookup",
        "SetVariable",
        "IfCondition",
    }

    def run(self, parsed: ParsedPipeline) -> Dict[str, Any]:
        activity_types = [activity.type for activity in parsed.activities]
        unique_types = sorted(set(activity_types))

        sources: List[str] = []
        destinations: List[str] = []
        transformation_summary: List[str] = []
        business_flow: List[str] = []
        unsupported: List[str] = []

        nested_count = 0

        for activity in parsed.activities:
            business_flow.append(f"{activity.name} ({activity.type})")

            if activity.type == "Copy":
                if activity.source:
                    sources.append(activity.source)
                if activity.destination:
                    destinations.append(activity.destination)
                transformation_summary.append(
                    f"Copies data from {activity.source or 'unknown source'} "
                    f"to {activity.destination or 'unknown destination'}."
                )

            elif activity.type == "Lookup":
                sources.append(activity.source or "lookup source")
                transformation_summary.append(
                    f"Executes lookup logic using {activity.expression or 'configured source/query'}."
                )

            elif activity.type == "SetVariable":
                transformation_summary.append(
                    f"Sets variable {activity.variable_name or 'unknown_variable'}."
                )

            elif activity.type == "IfCondition":
                nested_count += len(activity.children_true) + len(activity.children_false)
                transformation_summary.append(
                    f"Applies branching condition: {activity.expression or 'unknown condition'}."
                )

            elif activity.type not in self.SUPPORTED_ACTIVITIES:
                unsupported.append(activity.type)

        activity_count = len(parsed.activities)
        complexity = self._determine_complexity(activity_count, nested_count, unsupported)

        return {
            "pipeline_name": parsed.pipeline_name,
            "activity_count": activity_count,
            "activity_types": unique_types,
            "source": sorted(set(filter(None, sources))),
            "destination": sorted(set(filter(None, destinations))),
            "transformation_summary": transformation_summary,
            "complexity": complexity,
            "business_flow": business_flow,
            "unsupported_activities": sorted(set(unsupported)),
            "parameters": parsed.parameters,
            "variables": parsed.variables,
        }

    @staticmethod
    def _determine_complexity(
        activity_count: int,
        nested_count: int,
        unsupported: List[str],
    ) -> str:
        score = activity_count + nested_count + (2 * len(unsupported))

        if score <= 3:
            return "Low"
        if score <= 7:
            return "Medium"
        return "High"