"""
FastAPI backend for People Information Agent.

Provides REST API endpoints for querying both Anthropic SDK and LangChain agent versions.
"""

import time
import json
from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse, FileResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from datetime import datetime

# Import agents
from agent import create_people_information_agent
from agent_langchain import create_people_information_agent_langchain


# Request/Response Models
class QueryRequest(BaseModel):
    """Request model for agent query"""
    query: str
    agent: str  # "sdk" or "langchain"


class QueryResponse(BaseModel):
    """Response model for agent query"""
    success: bool
    agent: str
    query: str
    response: str | None = None
    error: str | None = None
    execution_time_ms: float | None = None


class AgentInfo(BaseModel):
    """Information about an agent"""
    name: str
    label: str
    description: str


class AgentsListResponse(BaseModel):
    """Response for listing available agents"""
    agents: list[AgentInfo]


class HealthResponse(BaseModel):
    """Health check response"""
    status: str
    timestamp: str


# Global agent instances (initialized at startup)
sdk_agent = None
langchain_agent = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Initialize agents on startup, cleanup on shutdown"""
    global sdk_agent, langchain_agent

    print("⚙️  Initializing agents...")

    try:
        # Initialize SDK agent
        print("Initializing Anthropic SDK agent...")
        sdk_agent = create_people_information_agent()
        print("✅ SDK agent initialized")

        # Initialize LangChain agent
        print("Initializing LangChain agent...")
        langchain_agent = create_people_information_agent_langchain()
        print("✅ LangChain agent initialized")

        print("✅ All agents ready!")
    except Exception as e:
        print(f"❌ Error initializing agents: {str(e)}")
        raise

    yield

    # Cleanup (if needed)
    print("Shutting down...")


# Create FastAPI app
app = FastAPI(
    title="People Information Agent API",
    description="Query people information using Anthropic SDK or LangChain agents",
    version="1.0.0",
    lifespan=lifespan
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Routes

@app.get("/", response_class=HTMLResponse)
async def serve_ui():
    """Serve the HTML UI"""
    try:
        with open("ui.html", "r") as f:
            return f.read()
    except FileNotFoundError:
        return HTMLResponse(
            "<h1>UI not found</h1><p>ui.html not found in current directory</p>",
            status_code=404
        )


@app.post("/api/agents/query", response_model=QueryResponse)
async def query_agent(request: QueryRequest):
    """
    Execute a query using the selected agent.

    Args:
        request: QueryRequest with query string and agent type

    Returns:
        QueryResponse with results or error
    """
    global sdk_agent, langchain_agent

    # Validate inputs
    if not request.query or not request.query.strip():
        raise HTTPException(status_code=400, detail="Query cannot be empty")

    if request.agent not in ["sdk", "langchain"]:
        raise HTTPException(
            status_code=400,
            detail="Invalid agent type. Must be 'sdk' or 'langchain'"
        )

    # Check agent initialization
    if request.agent == "sdk" and sdk_agent is None:
        raise HTTPException(status_code=500, detail="SDK agent not initialized")

    if request.agent == "langchain" and langchain_agent is None:
        raise HTTPException(status_code=500, detail="LangChain agent not initialized")

    # Execute query with timing
    start_time = time.time()

    try:
        if request.agent == "sdk":
            response = sdk_agent(request.query)
        else:  # langchain
            result = langchain_agent.invoke({
                "messages": [{"role": "user", "content": request.query}]
            })

            # Extract response from LangChain result
            if "messages" in result and len(result["messages"]) > 0:
                final_message = result["messages"][-1]
                if hasattr(final_message, "content"):
                    response = final_message.content
                else:
                    response = str(final_message)
            else:
                response = "No response generated"

        execution_time_ms = (time.time() - start_time) * 1000

        return QueryResponse(
            success=True,
            agent=request.agent,
            query=request.query,
            response=response,
            execution_time_ms=execution_time_ms
        )

    except Exception as e:
        execution_time_ms = (time.time() - start_time) * 1000
        print(f"Error executing query: {str(e)}")
        import traceback
        traceback.print_exc()

        return QueryResponse(
            success=False,
            agent=request.agent,
            query=request.query,
            error=str(e),
            execution_time_ms=execution_time_ms
        )


@app.get("/api/agents/list", response_model=AgentsListResponse)
async def list_agents():
    """Return list of available agents"""
    return AgentsListResponse(
        agents=[
            AgentInfo(
                name="sdk",
                label="Anthropic SDK",
                description="Direct SDK implementation with explicit tool-calling control"
            ),
            AgentInfo(
                name="langchain",
                label="LangChain",
                description="LangChain framework with ReAct agent pattern for automated tool usage"
            )
        ]
    )


@app.get("/api/health", response_model=HealthResponse)
async def health_check():
    """Health check endpoint"""
    return HealthResponse(
        status="ok",
        timestamp=datetime.now().isoformat()
    )


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
