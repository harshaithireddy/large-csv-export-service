from dataclasses import dataclass
from datetime import datetime

@dataclass
class ExportJob:
    export_id: str
    status: str
    total_rows: int
    processed_rows: int
    created_at: datetime
    completed_at: datetime | None
    error: str | None
    file_path: str
    cancelled: bool = False