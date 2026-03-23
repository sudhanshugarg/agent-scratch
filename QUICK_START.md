# Quick Start Guide

## Installation & Setup (2 minutes)

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Set API key (if not already set)
export ANTHROPIC_API_KEY=sk-...

# 3. Start the server
python -m uvicorn main:app --host 0.0.0.0 --port 8000

# 4. Open browser
open http://localhost:8000
```

That's it! The UI should load with both agents ready to use.

---

## Using the UI

1. **Enter a Query**: Type a person's name or question
   - Example: "Who is Alice Johnson?"
   - Example: "Bob Smith from Engineering"

2. **Select an Agent**: Choose between:
   - **Anthropic SDK** - Direct API with explicit control
   - **LangChain** - Framework-based ReAct agent

3. **Click Search** (or press Enter)
   - Watch for loading spinner
   - Response appears with execution time

4. **Compare Results** - Switch agents and run same query
   - See both responses side-by-side
   - Compare execution times

5. **Click Clear** to reset and start over

---

## Testing with API

### Test Query 1 - Direct Web Search + Internal DB
```bash
curl -X POST http://localhost:8000/api/agents/query \
  -H "Content-Type: application/json" \
  -d '{"query": "Who is Alice Johnson?", "agent": "sdk"}'
```

### Test Query 2 - Department Filtering
```bash
curl -X POST http://localhost:8000/api/agents/query \
  -H "Content-Type: application/json" \
  -d '{"query": "Tell me about Bob Smith from Engineering", "agent": "langchain"}'
```

### Test Query 3 - Both Tools Combined
```bash
curl -X POST http://localhost:8000/api/agents/query \
  -H "Content-Type: application/json" \
  -d '{"query": "Sarah Chen CTO?", "agent": "sdk"}'
```

### Test Query 4 - Single Tool
```bash
curl -X POST http://localhost:8000/api/agents/query \
  -H "Content-Type: application/json" \
  -d '{"query": "Search for Emma Davis", "agent": "langchain"}'
```

---

## Available Agents

### Anthropic SDK
- **Type**: Direct API usage
- **Control**: Explicit agent loop
- **Code**: ~220 lines
- **Speed**: 2.1-6.0 seconds per query
- **Best for**: Understanding agent mechanics

### LangChain
- **Type**: Framework abstraction
- **Control**: ReAct pattern automation
- **Code**: ~110 lines
- **Speed**: 2.3-5.8 seconds per query
- **Best for**: Production deployments

---

## API Endpoints

| Endpoint | Method | Purpose | Example |
|----------|--------|---------|---------|
| / | GET | Serve UI | `curl http://localhost:8000/` |
| /api/agents/query | POST | Query agent | `curl -X POST /api/agents/query ...` |
| /api/agents/list | GET | List agents | `curl http://localhost:8000/api/agents/list` |
| /api/health | GET | Health check | `curl http://localhost:8000/api/health` |

---

## Test Queries

Pre-configured test data includes employees:
- **Alice Johnson** - Senior Software Engineer
- **Bob Smith** - Engineering Manager
- **Carol Williams** - Product Manager
- **David Lee** - VP of Product
- **Sarah Chen** - Chief Technology Officer
- **Emma Davis** - Data Scientist
- **Frank Johnson** - Director of Data Science

All have mock web search results available.

---

## Troubleshooting

### Port 8000 Already in Use
```bash
python -m uvicorn main:app --port 8001
# Then open http://localhost:8001
```

### ImportError: No module named 'fastapi'
```bash
pip install -r requirements.txt
```

### ModuleNotFoundError: No module named 'anthropic'
```bash
pip install anthropic langchain langchain-anthropic langgraph fastapi uvicorn
```

### ANTHROPIC_API_KEY not found
```bash
# Set the key before running
export ANTHROPIC_API_KEY=sk-your-key-here
python -m uvicorn main:app --host 0.0.0.0 --port 8000
```

### UI not loading
- Make sure server is running: `python -m uvicorn main:app --host 0.0.0.0 --port 8000`
- Check browser console for errors (F12)
- Try incognito mode to clear cache
- Ensure `ui.html` is in same directory as `main.py`

---

## Files to Know

| File | Purpose |
|------|---------|
| `main.py` | FastAPI backend server |
| `ui.html` | Web user interface |
| `agent.py` | Anthropic SDK implementation |
| `agent_langchain.py` | LangChain implementation |
| `mock_data.py` | Test data (employees + web results) |
| `requirements.txt` | Python dependencies |
| `docs/index.html` | Knowledge book (10 chapters) |

---

## Documentation

- **README.md** - Full project guide
- **docs/index.html** - Interactive knowledge book
- **PROJECT_COMPLETION.md** - Project summary
- **DEPLOYMENT_SUMMARY.md** - Deployment details
- **UI_IMPLEMENTATION_PLAN.md** - Architecture details

---

## Common Commands

```bash
# Start server with auto-reload (development)
python -m uvicorn main:app --reload

# Start server (production)
python -m uvicorn main:app --host 0.0.0.0 --port 8000

# Test with curl
curl http://localhost:8000/api/health

# List all agents
curl http://localhost:8000/api/agents/list

# Run SDK agent directly
python agent.py

# Run LangChain agent directly
python agent_langchain.py
```

---

## What's Happening Behind the Scenes

1. **User types query and clicks Search**
2. **Frontend sends JSON to `/api/agents/query`**
3. **Backend validates request with Pydantic**
4. **Backend selects appropriate agent (SDK or LangChain)**
5. **Agent processes query:**
   - Analyzes which tools to use
   - Calls web_search and/or search_internal_db
   - Synthesizes results
   - Returns consolidated response
6. **Backend tracks execution time**
7. **Frontend receives JSON response**
8. **Frontend displays response with timing**

---

## Performance Expectations

- **Load UI**: < 1 second
- **Execute Query**: 2-6 seconds (depends on complexity)
- **Display Response**: < 1 second
- **Network**: < 100ms (local)

---

## Need Help?

1. Check **docs/index.html** for detailed explanations
2. Read **README.md** for complete documentation
3. Look at **PROJECT_COMPLETION.md** for technical details
4. Check **DEPLOYMENT_SUMMARY.md** for deployment help

---

**Ready to go! Start the server and open http://localhost:8000** 🚀
