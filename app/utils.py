from . import schemas
from typing import Dict, Any

def parse_transaction_json(data: Dict[str, Any]) -> schemas.FileUploadSchema:
    # Use Pydantic to validate and parse
    return schemas.FileUploadSchema(**data)