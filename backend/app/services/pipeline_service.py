import logging
from typing import Any, Dict

from app.agents.graph import build_graph
from app.schemas.requests import PipelineProcessRequest
from app.services.storage_service import StorageService
from app.utils.exceptions import InvalidADFJsonError

logger = logging.getLogger(__name__)


class PipelineService:
    def __init__(self, storage_service: StorageService) -> None:
        self.storage_service = storage_service
        self.graph = build_graph()

    def _resolve_payload(self, request: PipelineProcessRequest) -> Dict[str, Any]:
        if request.pipeline_json is not None:
            return request.pipeline_json

        if request.upload_id:
            try:
                return self.storage_service.load_uploaded_json(request.upload_id)
            except FileNotFoundError as exc:
                raise InvalidADFJsonError("Upload ID not found.") from exc

        raise InvalidADFJsonError("Either upload_id or pipeline_json must be provided.")

    def analyze(self, request: PipelineProcessRequest) -> Dict[str, Any]:
        payload = self._resolve_payload(request)
        logger.info("Starting pipeline analysis.")

        result = self.graph.invoke({"pipeline_json": payload})

        logger.info("Pipeline analysis completed for %s", result["analysis"]["pipeline_name"])

        return {
            "message": "Pipeline analyzed successfully.",
            "parsed_pipeline": result["parsed"].model_dump(),
            "analysis": result["analysis"],
            "documentation": result["documentation"],
        }

    def generate(self, request: PipelineProcessRequest) -> Dict[str, Any]:
        payload = self._resolve_payload(request)
        logger.info("Starting PySpark code generation.")

        result = self.graph.invoke({"pipeline_json": payload})
        file_path = self.storage_service.save_generated_code(
            filename=result["generated"]["filename"],
            code=result["generated"]["generated_code"],
        )

        logger.info("Generated code saved to %s", file_path)

        return {
            "message": "PySpark code generated successfully.",
            "parsed_pipeline": result["parsed"].model_dump(),
            "analysis": result["analysis"],
            "documentation": result["documentation"],
            "generated_code": result["generated"]["generated_code"],
            "generated_filename": result["generated"]["filename"],
            "download_endpoint": f"/download?filename={result['generated']['filename']}",
        }
