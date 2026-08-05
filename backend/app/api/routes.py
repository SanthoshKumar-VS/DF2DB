import json
from pathlib import Path

from fastapi import APIRouter, File, HTTPException, Query, UploadFile
from fastapi.responses import FileResponse

from app.schemas.requests import PipelineProcessRequest
from app.schemas.responses import (
    AnalyzeResponse,
    GenerateResponse,
    HealthResponse,
    UploadResponse,
)
from app.services.pipeline_service import PipelineService
from app.services.storage_service import StorageService
from app.utils.exceptions import InvalidADFJsonError, MissingFieldError

router = APIRouter()

storage_service = StorageService()
pipeline_service = PipelineService(storage_service=storage_service)


@router.get("/", include_in_schema=False)
def home():
    file_path = Path(__file__).resolve().parents[1] / "frontend" / "index.html"
    if not file_path.exists():
        raise HTTPException(status_code=404, detail="Frontend page not found.")
    return FileResponse(file_path, media_type="text/html")


@router.get("/health", response_model=HealthResponse)
def health_check() -> HealthResponse:
    return HealthResponse(status="ok", message="Service is healthy")


@router.post("/upload-json", response_model=UploadResponse)
async def upload_json(file: UploadFile = File(...)) -> UploadResponse:
    if not file.filename or not file.filename.endswith(".json"):
        raise HTTPException(status_code=400, detail="Only .json files are supported.")

    content = await file.read()

    try:
        payload = json.loads(content.decode("utf-8"))
    except json.JSONDecodeError as exc:
        raise HTTPException(status_code=400, detail=f"Invalid JSON file: {exc.msg}") from exc

    upload_id, saved_path = storage_service.save_uploaded_json(
        payload=payload,
        original_filename=file.filename,
    )

    return UploadResponse(
        message="JSON uploaded successfully.",
        upload_id=upload_id,
        filename=file.filename,
        saved_path=str(saved_path),
    )


@router.post("/analyze", response_model=AnalyzeResponse)
def analyze_pipeline(request: PipelineProcessRequest) -> AnalyzeResponse:
    try:
        result = pipeline_service.analyze(request=request)
        return AnalyzeResponse(**result)
    except (InvalidADFJsonError, MissingFieldError, ValueError) as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.post("/generate", response_model=GenerateResponse)
def generate_pyspark(request: PipelineProcessRequest) -> GenerateResponse:
    try:
        result = pipeline_service.generate(request=request)
        return GenerateResponse(**result)
    except (InvalidADFJsonError, MissingFieldError, ValueError) as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.get("/download")
def download_generated_file(
    filename: str = Query(..., description="Generated python filename"),
):
    file_path = storage_service.get_generated_file_path(filename)

    if not Path(file_path).exists():
        raise HTTPException(status_code=404, detail="Generated file not found.")

    return FileResponse(
        path=file_path,
        media_type="text/x-python",
        filename=filename,
    )