# LangChain Basic Agent Workflow Setup

## Overview
Build a **People Information Agent** that can intelligently search for information about individuals using both web search and internal database sources. The agent decides which tool to use based on the query and can combine results from multiple sources.

## Key Components

### 1. **Define Tools**
   Two primary tools for the people information agent:

   **Tool 1: Web Search**
   - Name: `web_search`
   - Description: Search the web for information about a person (name, occupation, accomplishments, etc.)
   - Input: person_name (string), optional query modifiers (e.g., "software engineer", "author")
   - Implementation: Simulated web search (returns mock results, or integrates with real API like SerpAPI)

   **Tool 2: Internal Database Search**
   - Name: `search_internal_db`
   - Description: Search internal company/organization database for employee or contact information
   - Input: person_name (string), optional filters (department, location, etc.)
   - Implementation: Query against mock database of employees/contacts (JSON file or in-memory)

### 2. **Initialize LLM**
   - Choose a language model (Claude, OpenAI, etc.)
   - Configure with API keys
   - Set any relevant model parameters (temperature, etc.)

### 3. **Create Agent**
   - Use LangChain's agent factory (e.g., `create_react_agent` or `create_tool_calling_agent`)
   - Pass the tools and LLM to the factory
   - Select appropriate agent type based on model capabilities

### 4. **Create Agent Executor**
   - Wrap the agent with an executor
   - Configure max iterations to prevent infinite loops
   - Add any optional handlers/callbacks

### 5. **Test the Workflow**
   - Create a simple test case with a user query
   - Run the agent and observe tool usage
   - Display the final response

## Workflow Flow
```
User Input (e.g., "Find information about John Smith")
  ↓
Agent analyzes query
  ↓
Agent decides: Use web_search? Internal DB? Both?
  ↓
Tool(s) execute and return results
  ↓
Agent synthesizes results from both sources
  ↓
Agent may trigger additional searches if needed
  ↓
Final consolidated response with information from both sources
```

## Example Scenarios
- "Who is Alice Johnson?" → Search both web and internal DB, consolidate results
- "Tell me about the CEO" → Query internal DB, supplement with web search for public profile
- "Find our software engineer named Bob" → Internal DB search with role filter, optionally web search for portfolio

## Implementation Approach
- Create mock implementations for both tools (no real API calls needed initially)
- Use LangChain's built-in agent types (ReAct agent recommended)
- Include verbose logging to see agent's reasoning and tool selection
- Test with various query types:
  - Internal-only queries (employees in our system)
  - Public figures (web search)
  - Hybrid queries (combining both sources)

## File Structure
- `agent.py` - Main agent setup, tool definitions, and execution
- `mock_data.py` - Mock internal database with employee/contact information
- `requirements.txt` - Python dependencies (langchain, openai/claude, etc.)
- `docs/index.html` - Knowledge book documenting learnings and concepts

## Knowledge Documentation
**IMPORTANT - Auto-Update Rule:** After EVERY significant task, query, implementation step, or discovery, automatically update `docs/index.html` without asking. Add new chapters or update existing ones with:
- Conceptual understanding (what is an agent, how agents work)
- LangChain specifics (agent types, tool calling, patterns)
- Project-specific learning (People Information Agent architecture, design decisions)
- Implementation patterns and code examples from actual work
- Best practices and common patterns discovered during development
- Lessons learned and debugging insights

The book is organized in chapters for easy navigation and is meant to be a living document that grows with our learnings. Make updates concise, clear, and actionable.
