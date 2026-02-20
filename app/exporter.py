import csv
import os
from .job_manager import get_job
import asyncpg

CHUNK_SIZE = 1000

async def run_export(pool, job, filters, columns, delimiter, quotechar):

    job.status = "processing"

    query = "SELECT {} FROM users WHERE 1=1".format(
        ",".join(columns)
    )

    if filters.get("country_code"):
        query += f" AND country_code = '{filters['country_code']}'"
    if filters.get("subscription_tier"):
        query += f" AND subscription_tier = '{filters['subscription_tier']}'"
    if filters.get("min_ltv"):
        query += f" AND lifetime_value >= {filters['min_ltv']}"

    async with pool.acquire() as conn:

        job.total_rows = await conn.fetchval(
            "SELECT COUNT(*) FROM (" + query + ") as sub"
        )

        with open(job.file_path, "w", newline="") as f:
            writer = csv.writer(f, delimiter=delimiter, quotechar=quotechar)
            writer.writerow(columns)

            async for record in conn.cursor(query):
                if job.cancelled:
                    break

                writer.writerow([record[col] for col in columns])
                job.processed_rows += 1

    if not job.cancelled:
        job.status = "completed"
        job.completed_at = job.created_at