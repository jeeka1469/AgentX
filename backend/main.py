from fastapi import FastAPI
from contextlib import asynccontextmanager
from .observability.otel import setup_tracing
from .observability.metrics import setup_metrics
from .api.routes import tasks, health

@asynccontextmanager
async def lifespan(app: FastAPI):
    setup_tracing()
    yield

app = FastAPI(title="Multi-Agent Runtime", lifespan=lifespan)
setup_metrics(app)

app.include_router(tasks.router)
app.include_router(health.router)
