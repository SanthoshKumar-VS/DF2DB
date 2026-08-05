import json
import uuid
from pathlib import Path
from typing import Any, Dict, Tuple


class StorageService:
    def __init__(self) -> None:
        self.base_dir = Path(__file__).resolve().parents[1]
        self.generated_dir = self.base_dir / "generated"
        self.uploads_dir = self.generated_dir / "uploads"

        self.generated_dir.mkdir(parents=True, exist_ok=True)
        self.uploads_dir.mkdir(parents=True, exist_ok=True)

    def save_uploaded_json(
        self,
        payload: Dict[str, Any],
        original_filename: str,
    ) -> Tuple[str, Path]:
        upload_id = str(uuid.uuid4())
        filename = f"{upload_id}_{original_filename}"
        file_path = self.uploads_dir / filename

        with file_path.open("w", encoding="utf-8") as file_obj:
            json.dump(payload, file_obj, indent=2)

        return upload_id, file_path

    def load_uploaded_json(self, upload_id: str) -> Dict[str, Any]:
        matches = list(self.uploads_dir.glob(f"{upload_id}_*.json"))
        if not matches:
            raise FileNotFoundError("Uploaded JSON not found.")
        with matches[0].open("r", encoding="utf-8") as file_obj:
            return json.load(file_obj)

    def save_generated_code(self, filename: str, code: str) -> Path:
        file_path = self.generated_dir / filename
        with file_path.open("w", encoding="utf-8") as file_obj:
            file_obj.write(code)
        return file_path

    def get_generated_file_path(self, filename: str) -> Path:
        return self.generated_dir / filename
