from fastapi import APIRouter, BackgroundTasks, Depends
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
import uuid
import json

from ...graph.graph import build_graph
from ...memory.checkpointer import get_checkpointer
from ...memory.redis_store import RedisStore
from ...observability.metrics import task_counter, task_latency

router = APIRouter(prefix="/api/v1", tags=["tasks"])
redis_store = RedisStore()

class TaskRequest(BaseModel):
    query: str

@router.post("/run")
async def submit_task(
    payload: TaskRequest,
    background_tasks: BackgroundTasks,
):
    task_id = str(uuid.uuid4())
    await redis_store.set_task_status(task_id, "pending")
    
    background_tasks.add_task(run_agent_pipeline, task_id, payload.query)
    task_counter.labels(status="submitted").inc()
    
    return {"task_id": task_id, "status": "pending"}


@router.get("/status/{task_id}")
async def get_status(task_id: str):
    # Fast path: check Redis cache first
    status = await redis_store.get_task_status(task_id)
    if status:
        return {"task_id": task_id, "status": status}
    # Slow path: check PostgreSQL
    # TODO: DB lookup
    return {"task_id": task_id, "status": "unknown"}


@router.get("/result/{task_id}")
async def get_result(task_id: str):
    checkpointer = await get_checkpointer()
    config = {"configurable": {"thread_id": task_id}}
    state = await checkpointer.aget_tuple(config)
    
    if not state:
        return {"error": "Task not found in checkpointer"}
        
    final_report = state.values.get("final_report")
    if not final_report:
        return {"error": "Final report not generated yet"}
        
    return {"final_report": final_report}


@router.get("/stream/{task_id}")
async def stream_events(task_id: str):
    """Server Sent Events"""
    async def event_generator():
        pubsub = await redis_store.subscribe_events(task_id)
        async for message in pubsub.listen():
            if message["type"] == "message":
                data = message["data"].decode()
                yield f"data: {data}\n\n"
                

                try:
                    parsed = json.loads(data)
                    if parsed.get("node") == "__end__" or "error" in parsed:
                        break
                except Exception:
                    pass
    
    return StreamingResponse(event_generator(), media_type="text/event-stream")


async def run_agent_pipeline(task_id: str, query: str):
    checkpointer = await get_checkpointer()
    graph = build_graph(checkpointer)
    
    config = {"configurable": {"thread_id": task_id}}
    initial_state = {
        "task_id": task_id,
        "original_query": query,
        "max_iterations": 3,
        "iteration_count": 0,
        "plan": [],
        "research_findings": [],
        "tool_calls_log": [],
        "messages": [],
        "error_log": [],
    }
    
    await redis_store.set_task_status(task_id, "running")
    
    try:
        async for event in graph.astream(initial_state, config):
            node_name = list(event.keys())[0]
            await redis_store.publish_event(task_id, {
                "node": node_name,
                "status": "completed",
            })
        
        await redis_store.set_task_status(task_id, "done")
        await redis_store.publish_event(task_id, {
            "node": "__end__",
            "status": "completed"
        })
        
    except Exception as e:
        await redis_store.set_task_status(task_id, "failed")
        await redis_store.publish_event(task_id, {
            "error": str(e)
        })