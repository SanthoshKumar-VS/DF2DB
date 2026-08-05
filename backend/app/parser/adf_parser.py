from typing import Any, Dict, List, Optional

from app.models.pipeline import ActivityNode, ParsedPipeline
from app.utils.exceptions import InvalidADFJsonError, MissingFieldError
from app.utils.helpers import normalize_activity_type


class ADFParser:
    def parse(self, payload: Dict[str, Any]) -> ParsedPipeline:
        if not payload:
            raise InvalidADFJsonError("ADF JSON is empty.")

        if "properties" not in payload:
            raise MissingFieldError("Missing required field: properties")

        pipeline_name = payload.get("name") or payload["properties"].get("name")
        if not pipeline_name:
            raise MissingFieldError("Pipeline name is missing.")

        properties = payload.get("properties", {})
        parameters = properties.get("parameters", {})
        variables = properties.get("variables", {})
        activities = properties.get("activities", [])

        if not isinstance(activities, list):
            raise InvalidADFJsonError("properties.activities must be a list.")

        parsed_activities = [self._parse_activity(activity) for activity in activities]

        return ParsedPipeline(
            pipeline_name=pipeline_name,
            parameters=parameters,
            variables=variables,
            activities=parsed_activities,
            linked_services=self._extract_linked_services(payload),
            datasets=self._extract_datasets(activities),
        )

    def _parse_activity(self, activity: Dict[str, Any]) -> ActivityNode:
        activity_name = activity.get("name", "unnamed_activity")
        raw_type = activity.get("type", "Unknown")
        activity_type = normalize_activity_type(raw_type)

        depends_on = [
            dep.get("activity")
            for dep in activity.get("dependsOn", [])
            if dep.get("activity")
        ]

        type_properties = activity.get("typeProperties", {})
        inputs = [
            item.get("referenceName")
            for item in activity.get("inputs", [])
            if item.get("referenceName")
        ]
        outputs = [
            item.get("referenceName")
            for item in activity.get("outputs", [])
            if item.get("referenceName")
        ]

        source = self._extract_source(activity_type, type_properties, inputs)
        destination = self._extract_destination(activity_type, type_properties, outputs)
        expression = self._extract_expression(activity_type, type_properties)

        children_true = []
        children_false = []

        if activity_type == "IfCondition":
            true_activities = type_properties.get("ifTrueActivities", [])
            false_activities = type_properties.get("ifFalseActivities", [])
            children_true = [self._parse_activity(child) for child in true_activities]
            children_false = [self._parse_activity(child) for child in false_activities]

        variable_name = None
        variable_value = None
        if activity_type == "SetVariable":
            variable_name = type_properties.get("variableName")
            value_obj = type_properties.get("value")
            if isinstance(value_obj, dict):
                variable_value = value_obj.get("value")
            else:
                variable_value = value_obj

        return ActivityNode(
            name=activity_name,
            type=activity_type,
            depends_on=depends_on,
            source=source,
            destination=destination,
            expression=expression,
            inputs=inputs,
            outputs=outputs,
            variable_name=variable_name,
            variable_value=variable_value,
            children_true=children_true,
            children_false=children_false,
            raw=activity,
        )

    @staticmethod
    def _extract_source(
        activity_type: str,
        type_properties: Dict[str, Any],
        inputs: List[str],
    ) -> Optional[str]:
        if activity_type == "Copy":
            source_obj = type_properties.get("source", {})
            return source_obj.get("type") or (inputs[0] if inputs else None)

        if activity_type == "Lookup":
            source_obj = type_properties.get("source", {})
            return source_obj.get("type") or (inputs[0] if inputs else "LookupSource")

        return inputs[0] if inputs else None

    @staticmethod
    def _extract_destination(
        activity_type: str,
        type_properties: Dict[str, Any],
        outputs: List[str],
    ) -> Optional[str]:
        if activity_type == "Copy":
            sink_obj = type_properties.get("sink", {})
            return sink_obj.get("type") or (outputs[0] if outputs else None)

        return outputs[0] if outputs else None

    @staticmethod
    def _extract_expression(
        activity_type: str,
        type_properties: Dict[str, Any],
    ) -> Optional[str]:
        if activity_type == "Lookup":
            source_obj = type_properties.get("source", {})
            if isinstance(source_obj, dict):
                query = source_obj.get("sqlReaderQuery")
                if query:
                    return query

        if activity_type == "IfCondition":
            expression = type_properties.get("expression")
            if isinstance(expression, dict):
                return expression.get("value")
            return expression

        return None

    @staticmethod
    def _extract_linked_services(payload: Dict[str, Any]) -> List[str]:
        results: List[str] = []

        def walk(node: Any) -> None:
            if isinstance(node, dict):
                if "linkedServiceName" in node and isinstance(node["linkedServiceName"], dict):
                    ref = node["linkedServiceName"].get("referenceName")
                    if ref:
                        results.append(ref)
                for value in node.values():
                    walk(value)
            elif isinstance(node, list):
                for item in node:
                    walk(item)

        walk(payload)
        return sorted(set(results))

    @staticmethod
    def _extract_datasets(activities: List[Dict[str, Any]]) -> List[str]:
        datasets: List[str] = []

        for activity in activities:
            for group in ("inputs", "outputs"):
                for item in activity.get(group, []):
                    ref = item.get("referenceName")
                    if ref:
                        datasets.append(ref)

        return sorted(set(datasets))
