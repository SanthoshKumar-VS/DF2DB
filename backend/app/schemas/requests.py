from typing import Any, Dict, Optional

from pydantic import BaseModel, model_validator


class PipelineProcessRequest(BaseModel):
    upload_id: Optional[str] = None
    pipeline_json: Optional[Dict[str, Any]] = None

    @model_validator(mode="after")
    def validate_input(self):
        if not self.upload_id and self.pipeline_json is None:
            raise ValueError("Either upload_id or pipeline_json must be provided.")
        return self
