from langgraph.checkpoint.postgres.aio import AsyncPostgresSaver
from psycopg_pool import AsyncConnectionPool
from ..config import settings

async def get_checkpointer() -> AsyncPostgresSaver:
    pool = AsyncConnectionPool(
        conninfo=settings.POSTGRES_DSN,
        max_size=20,
        kwargs={"autocommit": True},
    )
    checkpointer = AsyncPostgresSaver(pool)
    await checkpointer.setup()   # Create checkpoint tables
    return checkpointer
