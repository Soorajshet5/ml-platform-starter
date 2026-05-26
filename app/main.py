from fastapi import FastAPI
from contextlib import asynccontextmanager
from pydantic import BaseModel
import httpx
from app.agents.agent import run_agent

@asynccontextmanager
async def lifespan(app: FastAPI):
    app.state.http_client = httpx.AsyncClient()
    print("ML Platform started")
    yield
    await app.state.http_client.aclose()
    print("ML Platform shut down")

app = FastAPI(
    title="ML Platform Starter",
    description="Production RAG + Agents + Monitoring",
    version="1.0.0",
    lifespan=lifespan
)

class AgentRequest(BaseModel):
    message: str

@app.get("/")
async def root():
    return {"status": "ok", "service": "ml-platform-starter"}

@app.get("/health")
async def health():
    return {"status": "healthy"}

@app.post("/agent/run")
async def agent_run(request: AgentRequest):
    result = run_agent(request.message)
    return result
