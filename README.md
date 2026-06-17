# Multi-Agent Orchestration System

I built a fully containerized multi-agent AI runtime where agents plan, research, critique, self-correct, and generate structured reports autonomously.

This is an the entire AI backend.

---

# What Even Is This?

Imagine a user asks: Analyze the Voice AI startup ecosystem in India

Instead of throwing the entire problem at a single LLM, the system breaks the work into specialized agents.

```text
User
 ↓
Planner
 ↓
Researcher
 ↓
Tool Router
 ↓
Critic
 ↓
Reporter
```

Every agent has one job. Every agent passes work to the next. The Critic can even reject bad research and force the system to loop back and improve itself.

---

# The Stack Used for this

### Backend

* FastAPI
* Python
* LangGraph

### Memory & State

* PostgreSQL
* Redis

### LLMs

* Groq
* Llama 3.3 70B
* Llama 3.1 8B

### Search

* Tavily

### Observability

* Prometheus
* Grafana
* Jaeger
* OpenTelemetry

### Infrastructure

* Docker Compose

---

# Architecture Used:

```text
                     User Request
                           │
                           ▼
                    FastAPI Layer
                           │
                           ▼
                    LangGraph Graph
                           │
         ┌─────────────────┼─────────────────┐
         ▼                 ▼                 ▼

      Planner         Researcher        Tool Router
                                            │
                                            ▼
                                      Tavily Search

                           ▼
                        Critic
                           │
                  pass? yes/no
                           │
          ┌────────────────┴───────────────┐
          ▼                                ▼

      Reporter                     Retry Research

                           ▼
                     Final Report
```

---

# Why Both PostgreSQL And Redis?

I'm using both of them as they both solve completely different problems.

### PostgreSQL = Long Term Memory

Postgres stores:

* Agent checkpoints
* Task history
* Final reports
* Durable state

If the system crashes, Postgres remembers everything.

---

but on the other hand 

### Redis = Live Coordination

Redis handles:

* Pub/Sub events
* Task status
* Streaming updates
* Agent communication

Redis is the reason to see logging like:

```text
Planner running...
Researching...
Critic reviewing...
Generating report...
```

in real time.

Postgres remembers the tasks. Redis shows you the work happening. Whole Big difference.

---

# What Happens When I Submit A Prompt?

Let me walk you through this.

---

## Step 1 — Request Hits FastAPI

User sends:

```text
Analyze quantum computing
```

to:

```http
POST /api/v1/run
```

FastAPI:

* Creates a Task ID
* Saves status = pending
* Returns immediately

It doesn't have a waiting period or doesn't freeze.

---

## Step 2 — Background Work Starts

FastAPI spawns a background task.

That worker:

* Loads LangGraph
* Connects PostgreSQL
* Loads Redis
* Initializes agents

Then starts execution.

---

## Step 3 — Planner Agent

The planner looks at:

```text
Analyze quantum computing
```

and converts it into:

```text
1. Research current state
2. Find major protocols
3. Identify security challenges
4. Analyze adoption trends
5. Summarize future expectations and etc etc
```

Now the problem becomes manageable.

---

## Step 4 — Research Agent

The Researcher starts attacking those subtasks.

But it doesn't actually search itself.

Instead it says:

```text
Heloo Tool Router,
I need this this this information.
```

---

## Step 5 — Tool Router

The Tool Router is basically the worker node.

It executes tools like:

Web Search
Scraper
Calculator
Summarizer


For web search:

```text
Researcher
 ↓
Tool Router
 ↓
Tavily
 ↓
Internet
```

Results come back into the graph.

---

## Step 6 — Critic Agent

This is a part that is my favourite as here critic is doing a crazy thing. The Critic doesn't do research. It judges research. It looks at everything gathered so far and scores it.

Example:

```json
{
  "score": 8,
  "passed": true
}
```

or

```json
{
  "score": 5,
  "passed": false,
  "reason": "Need more sources"
}
```

If the score is bad:

```text
Critic
 ↓
Researcher
 ↓
More Data
 ↓
Critic Again
```

it is going to be a Self-correction loop.

---

## Step 7 — Reporter Agent

Once the Critic approves: The Reporter takes all findings and generates:

* Executive Summary
* Key Findings
* Analysis
* Sources
* Final Conclusion

Everything comes back as clean markdown.

---

# Live Streaming

One thing I didn't want:

```text
Run task
Wait 30 seconds
Hope it works
```

Nah. So I implemented SSE(Server Sent Events). The terminal connects to:

```http
GET /stream/{task_id}
```

and receives live updates:

```text
Planner Started
Planner Completed

Researching Sources
Critic Reviewing
Generating Report
```

all in real time.

---

# Memory System

LangGraph checkpoints every step so if something crashes:

```text
Planner ✓
Researcher ✓
Critic ✓

or Server Crash
```

the graph can resume from saved state.

No starting over or No losing progress.

---

# Observability

I had this thought in mind for suppose i am building AI system and I can't see what's happening internally, so i would be basically flying blind and that is the reason I made every component monitored.

---

## Prometheus

Tracks:

* Request count
* Latency
* Token usage
* Task throughput

---

## Grafana

Visual dashboards.

Things I monitor:

* P95 latency
* Active tasks
* Critic pass rate
* Tool success rate
* Token consumption

---

## Jaeger

Distributed tracing.

I can literally see:

```text
Request
 ├─ Planner
 ├─ Researcher
 │   ├─ Tavily Search
 │   └─ Scraper
 ├─ Critic
 └─ Reporter
```

and identify bottlenecks instantly.

---

# Problems I Faced during Exec.

## PostgreSQL Connection Bug

Spent way too long debugging this.

I accidentally used:

```text
postgresql+psycopg://
```

instead of:

```text
postgresql://
```

Connection pool immediately exploded. Fixed the DSN and Everything worked.

---

## Groq Token Limits

The Critic agent kept dying.
Why? Because free-tier Groq has strict limits.

Solution:

* Reduced Tavily results
* Truncated search content
* Shrinked prompts

Token usage dropped massively.

Problem solved.

---

## Infinite SSE Loop

Everything finished. Terminal still sat there forever. Turns out the Redis subscriber had no stop condition.

Added:

```text
__end__
```

event. Connection closes cleanly now.

---

## Memory Wasn't Persisting

Reports vanished after execution. After digging through LangGraph internals I realized:

```python
graph.compile()
```

was a wrong process as it was not storing anything.

Needed:

```python
graph.compile(
    checkpointer=checkpointer
)
```

After that:
Permanent memory.

# Conclusion

This project started as:

```text
Can I build agents that talk to each other? like Openclaw or smt like that.
```

and ended up becoming a complete production-ready AI runtime with memory, observability, self-correction, streaming, and fault tolerance. Honestly one of the coolest systems I've built so far.