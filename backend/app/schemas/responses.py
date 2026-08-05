from typing import Any, Dict

from pydantic import BaseModel


class HealthResponse(BaseModel):
    status: str
    message: str


class UploadResponse(BaseModel):
    message: str
    upload_id: str
    filename: str
    saved_path: str


class AnalyzeResponse(BaseModel):
    message: str
    parsed_pipeline: Dict[str, Any]
    analysis: Dict[str, Any]
    documentation: Dict[str, Any]


class GenerateResponse(BaseModel):
    message: str
    parsed_pipeline: Dict[str, Any]
    analysis: Dict[str, Any]
    documentation: Dict[str, Any]
    generated_code: str
    generated_filename: str
    download_endpoint: str
