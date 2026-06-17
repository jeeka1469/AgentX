from prometheus_client import Counter, Histogram, Gauge
from prometheus_fastapi_instrumentator import Instrumentator

# Task-level metrics
task_counter = Counter(
    "agent_tasks_total",
    "Total tasks by status",
    ["status"]
)

task_latency = Histogram(
    "agent_task_duration_seconds",
    "Task completion time by agent node",
    ["node_name"],
    buckets=[0.5, 1.0, 2.5, 5.0, 10.0, 30.0, 60.0]
)

active_tasks = Gauge(
    "agent_active_tasks",
    "Currently running tasks"
)

llm_token_counter = Counter(
    "llm_tokens_total",
    "Total LLM tokens consumed",
    ["model", "direction"]   # direction
)

tool_call_counter = Counter(
    "tool_calls_total",
    "Tool invocations",
    ["tool_name", "status"]   # status
)

critique_pass_rate = Counter(
    "critic_decisions_total",
    "Critic pass/fail decisions",
    ["decision"]   # decision
)

def setup_metrics(app):
    Instrumentator().instrument(app).expose(app, endpoint="/metrics")
