import asyncpg
import os
import asyncio

DATABASE_URL = os.getenv("DATABASE_URL")

MAX_RETRIES = 120   # 120 attempts
RETRY_DELAY = 5     # 5 seconds

async def get_pool():

    for attempt in range(MAX_RETRIES):
        try:
            print(f"Connecting to DB (attempt {attempt+1})...")
            pool = await asyncpg.create_pool(DATABASE_URL)
            print("Database connected successfully.")
            return pool

        except Exception as e:
            print(f"DB connection failed: {e}")

            if attempt == MAX_RETRIES - 1:
                raise e

            await asyncio.sleep(RETRY_DELAY)