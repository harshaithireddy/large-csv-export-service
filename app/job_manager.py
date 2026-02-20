import uuid
from datetime import datetime
from .models import ExportJob

jobs = {}

def create_job(file_path):
    export_id = str(uuid.uuid4())
    job = ExportJob(
        export_id=export_id,
        status="pending",
        total_rows=0,
        processed_rows=0,
        created_at=datetime.utcnow(),
        completed_at=None,
        error=None,
        file_path=file_path
    )
    jobs[export_id] = job
    return job

def get_job(export_id):
    return jobs.get(export_id)

def cancel_job(export_id):
    job = jobs.get(export_id)
    if job:
        job.cancelled = True
        job.status = "cancelled"