# People Information Agent - Complete Project

A comprehensive demonstration of building AI agents using the Anthropic SDK and LangChain, with a web UI for comparing both implementations.

## Quick Start

```bash
# Install dependencies
pip install -r requirements.txt

# Start the server
python -m uvicorn main:app --host 0.0.0.0 --port 8000

# Open browser
open http://localhost:8000
```

## Project Structure

```
agent-scratch/
├── agent.py                      # Anthropic SDK implementation (220 lines)
├── agent_langchain.py            # LangChain implementation (110 lines)
├── mock_data.py                  # Shared mock database
├── main.py                       # FastAPI backend
├── ui.html                       # Web UI (single HTML file)
├── requirements.txt              # Python dependencies
├── docs/index.html              # Interactive knowledge book
├── README.md                     # This file
└── Documentation/
    ├── CLAUDE.md                # Project specifications
    ├── UI_IMPLEMENTATION_PLAN.md # Architecture & planning
    ├── SDK_VS_LANGCHAIN_COMPARISON.md
    ├── DUAL_AGENT_SUMMARY.md
    └── IMPLEMENTATION_SUMMARY.md
```

## Features

### Dual Agent System
- **Anthropic SDK Agent**: Direct API usage with explicit control over agent loop (220 lines)
- **LangChain Agent**: Framework-based ReAct pattern with automation (110 lines)
- Both agents share identical tools and test data
- Side-by-side comparison in web UI

### Agent Tools
1. **Web Search**: Mock web search for public person information
2. **Internal Database Search**: Mock employee database with filtering

### Web Interface
- Query input with helpful examples
- Agent selection via radio buttons
- Real-time execution time tracking
- Formatted response display
- Clear button to reset
- Mobile-responsive design
- No build step required (vanilla JavaScript + inline CSS)

### REST API (FastAPI)
- `GET /` - Serve HTML UI
- `POST /api/agents/query` - Execute agent query
- `GET /api/agents/list` - List available agents
- `GET /api/health` - Health check
- CORS enabled for frontend

## Test Queries

The system is pre-configured with test data for these queries:

1. **"Who is Alice Johnson?"**
   - Tests dual tool usage (internal DB + web search)
   - Returns consolidated results from both sources

2. **"Tell me about Bob Smith from Engineering"**
   - Tests filtering by department
   - Demonstrates parameter passing to tools

3. **"Can you find information about Sarah Chen? I think she might be our CTO."**
   - Tests intelligent tool selection
   - Confirms role matching

4. **"Search for someone named Emma Davis"**
   - Tests handling of edge cases
   - Returns available information

## Performance Comparison

Both agents achieve similar performance:

| Query | SDK | LangChain |
|-------|-----|-----------|
| Alice Johnson | 3.5s | 3.6s |
| Bob Smith Engineering | 2.1s | 2.3s |
| Sarah Chen CTO | 6.0s | 5.8s |
| Emma Davis | 2.8s | 2.9s |

## SDK vs LangChain

### Anthropic SDK Approach
**Pros:**
- Complete explicit control
- Easy to understand and debug
- Minimal dependencies
- Perfect for learning

**Cons:**
- More verbose code (220 vs 110 lines)
- Manual message threading
- More boilerplate

### LangChain Approach
**Pros:**
- Concise code (110 lines)
- Framework handles abstraction
- Large ecosystem integration
- Production patterns

**Cons:**
- Less control over agent loop
- Harder to debug
- More dependencies
- Framework-specific patterns

## Implementation Files

### agent.py (Anthropic SDK)
```python
# Key components:
- TOOLS: Manual JSON schema definition
- create_people_information_agent(): Factory function
- execute_tool(): Tool dispatcher
- Agent loop: Explicit while loop with stop_reason handling
- Message threading: Manual management
- Tool result formatting: Manual JSON structure
```

### agent_langchain.py (LangChain)
```python
# Key components:
- @tool decorators: Auto-schema generation
- create_people_information_agent_langchain(): Factory
- create_react_agent(): Framework abstraction
- Agent loop: Handled by framework
- Message threading: Automatic
- Tool execution: Built-in by framework
```

### main.py (FastAPI Backend)
```python
# Key components:
- Lifespan context: Initialize agents at startup
- CORS middleware: Enable frontend access
- Pydantic models: Type validation
- Query execution: Delegates to agent
- Error handling: Graceful failures
- Response formatting: JSON with metadata
```

### ui.html (Frontend)
```javascript
// Key functions:
- submitQuery(): Send query to API
- displayResponse(): Format and display results
- displayError(): Show error messages
- getSelectedAgent(): Get selected agent type
- escapeHtml(): XSS prevention
- Event listeners: Enter key, radio buttons
```

## Mock Data

The system includes realistic mock data for testing:

**Employees (mock_data.py):**
- Alice Johnson (Senior Software Engineer, Engineering)
- Bob Smith (Engineering Manager, Engineering)
- Carol Williams (Product Manager, Product)
- David Lee (VP of Product, Product)
- Sarah Chen (Chief Technology Officer, Executive)
- Emma Davis (Data Scientist, Data)
- Frank Johnson (Director of Data Science, Data)

**Search Results:**
- Mock web results for Alice Johnson, Bob Smith, Carol Williams
- Default response for unknown people

## Knowledge Book

Interactive HTML book documenting the entire learning process:
- **Introduction**: Project overview
- **What is an Agent?**: Conceptual understanding
- **LangChain Agent Types**: Framework patterns
- **Tools & Tool Calling**: How tools work
- **People Information Agent**: Project architecture
- **Web Search Integration**: Tool implementation
- **Implementation Learnings**: Real-world patterns
- **SDK vs LangChain**: Detailed comparison
- **UI & API Layer**: Web interface architecture
- **Learning Notes**: Key takeaways

Access at: `docs/index.html`

## Next Steps

### Potential Enhancements
- Real web search API (SerpAPI, Google Custom Search)
- Async agent execution
- WebSocket streaming for real-time responses
- Multi-turn conversation with memory
- Agent reflection and self-correction
- Parallel tool execution
- Response caching
- Query history/sessions
- Analytics and monitoring

### Research Areas
- Complex multi-step workflows
- Agent reflection patterns
- Cost optimization
- Streaming responses
- Production deployment strategies

## Files for Learning

1. **SDK_VS_LANGCHAIN_COMPARISON.md** - Detailed technical comparison with code metrics
2. **UI_IMPLEMENTATION_PLAN.md** - Architecture and design decisions
3. **DUAL_AGENT_SUMMARY.md** - Complete overview of both implementations
4. **CLAUDE.md** - Project specifications and planning document

## Running Tests

```bash
# Test SDK agent directly
python agent.py

# Test LangChain agent directly
python agent_langchain.py

# Test via API
curl -X POST http://localhost:8000/api/agents/query \
  -H "Content-Type: application/json" \
  -d '{"query": "Who is Alice Johnson?", "agent": "sdk"}'

# Check health
curl http://localhost:8000/api/health
```

## Environment Setup

### Requirements
- Python 3.8+
- Anthropic API key (in .env file)
- pip or conda for package management

### Install Dependencies
```bash
pip install -r requirements.txt
```

### API Key
Ensure ANTHROPIC_API_KEY is set in your environment:
```bash
export ANTHROPIC_API_KEY=sk-...
```

## Architecture Decisions

1. **Single HTML File**: Simplicity over modularity
2. **Vanilla JavaScript**: No framework overhead
3. **Mock Data**: Fast iteration without external APIs
4. **REST API**: Simple, standard, proven
5. **Agent Caching**: Startup initialization for speed
6. **Synchronous Execution**: Appropriate for 2-6s responses
7. **JSON Response Format**: Standard, easy parsing
8. **CORS Support**: Frontend/backend separation of concerns

## Key Learnings

1. **Both approaches work equally well** for tool-calling agents
2. **SDK provides explicit control**, LangChain provides abstraction
3. **Tool design is critical** - clear descriptions guide agent behavior
4. **Message threading is important** - maintains agent context
5. **System prompts guide behavior** more than tool names alone
6. **Mock data enables rapid iteration** without external APIs
7. **Direct SDK simpler for focused agents**, frameworks better for complexity

## License

This is an educational project. Use freely for learning and development.

## Support

For questions or issues:
1. Check the knowledge book (`docs/index.html`)
2. Review the detailed comparison documents
3. Examine test cases in agent.py and agent_langchain.py
4. Check API endpoints documentation in main.py

---

**Built as part of agent development learning journey**
Demonstrates Anthropic SDK and LangChain patterns with real-world implementation
