# FastAPI + HTML UI Implementation Plan

## Overview
Build a web UI on top of the dual-agent system (Anthropic SDK and LangChain versions) using:
- **Backend**: FastAPI REST API
- **Frontend**: Single HTML file with vanilla JavaScript
- **Features**: Toggle between SDK and LangChain agents, simple request/response (no streaming)

---

## Architecture

```
┌─────────────────────────────────────────┐
│   HTML/Vanilla JS Frontend (1 file)     │
│  - Query input form                     │
│  - Agent toggle (SDK vs LangChain)      │
│  - Response display                     │
│  - Styling with CSS                     │
└────────────────┬────────────────────────┘
                 │ REST API (JSON)
                 ↓
┌─────────────────────────────────────────┐
│      FastAPI Backend (main.py)          │
│  ├─ GET  /                              │
│  ├─ POST /api/agents/query              │
│  ├─ GET  /api/agents/list               │
│  └─ GET  /api/health                    │
└────────────────┬────────────────────────┘
                 │
         ┌───────┴───────┐
         ↓               ↓
    agent.py      agent_langchain.py
   (SDK impl)     (LangChain impl)
         │               │
         └───────┬───────┘
                 ↓
          mock_data.py
        (shared tools)
```

---

## File Structure

```
agent-scratch/
├── agent.py                    # Existing: Anthropic SDK agent
├── agent_langchain.py          # Existing: LangChain agent
├── mock_data.py                # Existing: Mock database
├── requirements.txt            # Existing: Dependencies
├── main.py                     # NEW: FastAPI backend
├── ui.html                     # NEW: Frontend (single file)
├── static/
│   └── style.css              # NEW: Embedded in ui.html (optional separate file)
└── docs/
    └── index.html             # Existing: Knowledge book (to be updated)
```

---

## FastAPI Backend (main.py)

### Endpoints

#### 1. GET `/`
Serves the UI HTML file
- **Response**: HTML page
- **Purpose**: Access the web interface

#### 2. POST `/api/agents/query`
Executes a query using selected agent
- **Request**:
  ```json
  {
    "query": "Who is Alice Johnson?",
    "agent": "sdk"  // or "langchain"
  }
  ```
- **Response**:
  ```json
  {
    "success": true,
    "agent": "sdk",
    "query": "Who is Alice Johnson?",
    "response": "Alice Johnson is a Senior Software Engineer...",
    "execution_time_ms": 1234
  }
  ```
- **Error Response**:
  ```json
  {
    "success": false,
    "error": "Invalid agent type",
    "agent": "unknown"
  }
  ```

#### 3. GET `/api/agents/list`
Returns available agents
- **Response**:
  ```json
  {
    "agents": [
      {
        "name": "sdk",
        "label": "Anthropic SDK",
        "description": "Direct SDK implementation with explicit control"
      },
      {
        "name": "langchain",
        "label": "LangChain",
        "description": "LangChain framework with ReAct agent pattern"
      }
    ]
  }
  ```

#### 4. GET `/api/health`
Health check endpoint
- **Response**:
  ```json
  {
    "status": "ok",
    "timestamp": "2026-03-23T15:30:45.123456"
  }
  ```

### Implementation Details

```python
# main.py structure
- Import FastAPI, agents, Pydantic models
- Create Pydantic request/response models
- Initialize both agents (sdk and langchain)
- Define endpoints with proper error handling
- CORS middleware for frontend access
- Uvicorn config for running

# Key decisions:
- No async/await needed (agents are synchronous)
- Cache agent instances in memory
- Timeout handling (set max 30s per query)
- Graceful error handling with meaningful messages
```

---

## HTML Frontend (ui.html)

### Structure

```html
<!DOCTYPE html>
<html>
<head>
  <title>People Information Agent</title>
  <style>
    /* Styling here */
    - Header with title and description
    - Main container with max-width
    - Form styling
    - Toggle switch for agent selection
    - Response display area with good typography
    - Loading state styling
    - Error styling
  </style>
</head>
<body>
  <header>
    <h1>People Information Agent</h1>
    <p>Search for people using web search or internal database</p>
  </header>

  <main>
    <div class="controls">
      <div class="form-group">
        <label for="query">Enter person name or query:</label>
        <input type="text" id="query" placeholder="e.g., Alice Johnson, Bob Smith from Engineering">
      </div>

      <div class="agent-selector">
        <label>Agent Type:</label>
        <div class="toggle-switch">
          <input type="radio" id="agent-sdk" name="agent" value="sdk" checked>
          <label for="agent-sdk">Anthropic SDK</label>

          <input type="radio" id="agent-langchain" name="agent" value="langchain">
          <label for="agent-langchain">LangChain</label>
        </div>
      </div>

      <button id="submit-btn" onclick="submitQuery()">Search</button>
    </div>

    <div id="response-area">
      <div id="loading" style="display: none;">Loading...</div>
      <div id="response-content"></div>
      <div id="error-content" style="display: none;"></div>
    </div>
  </main>

  <script>
    // JavaScript logic here
    - submitQuery() function
    - API call to /api/agents/query
    - Response display logic
    - Error handling
    - Loading state management
    - Enter key support for query
  </script>
</body>
</html>
```

### JavaScript Logic

```javascript
// Key functions:
- submitQuery(): Send query to backend
- displayResponse(data): Format and show response
- displayError(message): Show error message
- setLoading(isLoading): Toggle loading state
- getSelectedAgent(): Get "sdk" or "langchain"
- API fetch with error handling and timeouts
```

---

## Integration Flow

### User Interaction Sequence
1. User enters query in text input
2. User selects agent (SDK or LangChain) via radio buttons
3. User clicks "Search" button (or presses Enter)
4. Frontend:
   - Shows loading state
   - Disables submit button
   - Calls `POST /api/agents/query`
5. FastAPI Backend:
   - Receives query and agent type
   - Validates inputs
   - Instantiates selected agent
   - Executes query
   - Measures execution time
   - Returns response as JSON
6. Frontend:
   - Hides loading state
   - Displays agent response
   - Shows execution time
   - Re-enables submit button
7. User can:
   - Enter new query
   - Switch agent and re-run same query
   - See different responses from both agents

---

## Implementation Steps (Order of Execution)

### Phase 1: Backend Setup (Step 1-2)
1. **Create main.py** with FastAPI boilerplate
   - CORS configuration
   - Static file serving
   - Health check endpoint

2. **Implement agent query endpoint** (`POST /api/agents/query`)
   - Create Pydantic models for request/response
   - Import both agents from agent.py and agent_langchain.py
   - Implement query execution logic
   - Add error handling

### Phase 2: Agent Integration (Step 3-4)
3. **Instantiate both agents** at startup
   - SDK agent instance
   - LangChain agent instance
   - Handle initialization errors

4. **Test backend endpoints** with curl/Postman
   - GET /api/health
   - GET /api/agents/list
   - POST /api/agents/query with both agent types

### Phase 3: Frontend Development (Step 5-6)
5. **Create ui.html** with basic structure
   - HTML form with query input
   - Agent selection (radio buttons)
   - Response display area
   - Basic CSS styling

6. **Implement JavaScript logic**
   - Form submission handler
   - API calls to backend
   - Response formatting and display
   - Error handling
   - Loading state management

### Phase 4: Integration & Testing (Step 7-8)
7. **End-to-end testing**
   - Test all 4 test queries with both agents
   - Verify response formatting
   - Test error cases

8. **Update knowledge book**
   - Add chapter on "UI & API Layer"
   - Include architecture diagram
   - Document endpoints and usage

---

## Key Technical Decisions

| Decision | Rationale |
|----------|-----------|
| **Single HTML file** | Simplicity, easy deployment, no build step |
| **Vanilla JavaScript** | No dependencies, lightweight, sufficient for this UI |
| **Radio buttons for agent selection** | Clear, mutually exclusive choice |
| **No streaming** | Simpler implementation, acceptable for response times (~2-5s) |
| **REST API** | Standard, simple, no WebSocket complexity |
| **CORS enabled** | Frontend and backend may be on different ports |
| **JSON response format** | Standard, easy parsing in JavaScript |
| **Execution time tracking** | Shows performance difference between agents |

---

## Testing Strategy

### Test Cases
1. **Basic Query**: "Who is Alice Johnson?" (should work with both agents)
2. **Filtered Query**: "Bob Smith from Engineering" (tests database filtering)
3. **Role Query**: "Sarah Chen CTO?" (tests both tools working together)
4. **Not Found Query**: "Emma Davis" (handles missing person gracefully)
5. **Agent Toggle**: Run same query with both agents, compare responses
6. **Error Handling**:
   - Empty query
   - Invalid agent type
   - Backend unreachable
   - Query execution timeout

### Success Criteria
- Both agents return responses in <5s
- Frontend displays responses clearly
- Toggle between agents works smoothly
- Execution times visible and accurate
- Error messages are helpful
- No console errors in browser

---

## Deployment Considerations

### Running Locally
```bash
# Terminal 1: Start FastAPI server
python -m uvicorn main:app --reload --host 0.0.0.0 --port 8000

# Terminal 2 (Optional): Open UI
open http://localhost:8000
```

### Environment Setup
- Python 3.8+
- Dependencies in requirements.txt already present
- No additional packages needed for FastAPI (add to requirements.txt)

### Future Enhancements (Not in Scope)
- Async agent execution
- WebSocket for streaming responses
- Response history/sessions
- Analytics on query patterns
- Theme customization (dark mode)
- Response caching

---

## Files to Create

| File | Purpose | Approx Size |
|------|---------|-------------|
| main.py | FastAPI backend | ~150-180 lines |
| ui.html | Frontend HTML+JS+CSS | ~250-300 lines |

## Files to Update

| File | Update |
|------|--------|
| requirements.txt | Add `fastapi` and `uvicorn` |
| docs/index.html | Add chapter on UI/API layer |
| CLAUDE.md | Update project status |

---

## Success Metrics
- ✅ Both agents accessible via single web interface
- ✅ Query execution times < 5s
- ✅ All 4 test queries work with both agents
- ✅ Agent toggle works seamlessly
- ✅ Error handling is graceful
- ✅ Code is documented and clean

