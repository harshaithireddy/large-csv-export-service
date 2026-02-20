from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import FileResponse, StreamingResponse
import os
import asyncio
import gzip

from .db import get_pool
from .job_manager import create_job, get_job, cancel_job
from .exporter import run_export

app = FastAPI()

@app.on_event("startup")
async def startup():
    app.state.pool = await get_pool()

@app.get("/health")
async def health():
    return {"status": "ok"}

@app.post("/exports/csv", status_code=202)
async def initiate_export(request: Request):

    params = dict(request.query_params)
    columns = params.get("columns")
    columns = columns.split(",") if columns else [
        "id","name","email","signup_date",
        "country_code","subscription_tier","lifetime_value"
    ]

    delimiter = params.get("delimiter", ",")
    quotechar = params.get("quoteChar", '"')

    file_path = f"/app/exports/export_{os.urandom(4).hex()}.csv"

    job = create_job(file_path)

    asyncio.create_task(
        run_export(
            app.state.pool,
            job,
            params,
            columns,
            delimiter,
            quotechar
        )
    )

    return {"exportId": job.export_id, "status": job.status}

@app.get("/exports/{export_id}/status")
async def status(export_id: str):

    job = get_job(export_id)
    if not job:
        raise HTTPException(404)

    percentage = (
        (job.processed_rows / job.total_rows) * 100
        if job.total_rows else 0
    )

    return {
        "exportId": job.export_id,
        "status": job.status,
        "progress": {
            "totalRows": job.total_rows,
            "processedRows": job.processed_rows,
            "percentage": percentage
        },
        "error": job.error,
        "createdAt": job.created_at,
        "completedAt": job.completed_at
    }

@app.delete("/exports/{export_id}", status_code=204)
async def cancel(export_id: str):
    cancel_job(export_id)
    return

@app.get("/exports/{export_id}/download")
async def download(export_id: str, request: Request):

    job = get_job(export_id)
    if not job or job.status != "completed":
        raise HTTPException(404)

    accept_encoding = request.headers.get("accept-encoding", "")

    if "gzip" in accept_encoding:
        async def gzip_stream():
            with open(job.file_path, "rb") as f:
                yield gzip.compress(f.read())
        return StreamingResponse(
            gzip_stream(),
            headers={"Content-Encoding": "gzip"},
            media_type="text/csv"
        )

    return FileResponse(
        job.file_path,
        media_type="text/csv",
        filename=f"export_{export_id}.csv"
    )