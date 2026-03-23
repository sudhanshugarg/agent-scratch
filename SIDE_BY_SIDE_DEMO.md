# Side-by-Side Implementation Comparison

## Running Both Agents

### SDK Version
```bash
$ python agent.py
```

Output shows:
- Each iteration of the agent loop
- Each `stop_reason` from Claude
- Each tool called with exact inputs
- Tool results returned
- Final consolidated response

### LangChain Version
```bash
$ python agent_langchain.py
```

Output is similar but:
- Agent loop is abstracted (you don't see iterations)
- Tool calls are still logged
- Final response appears directly

**Result**: Both produce identical final responses but SDK shows more detail.

---

## Code Side-by-Side: Defining Tools

### SDK Approach
```python
# Define tools as JSON schema
TOOLS = [
    {
        "name": "web_search",
        "description": "Search the web for information about a person",
        "input_schema": {
            "type": "object",
            "properties": {
                "person_name": {
                    "type": "string",
                    "description": "Full name of the person"
                }
            },
            "required": ["person_name"]
        }
    }
]

def web_search(person_name: str) -> str:
    # Implementation
    return json.dumps(results)
```

### LangChain Approach
```python
# Define tools with decorator
@tool
def web_search(person_name: str) -> str:
    """Search the web for information about a person.

    Args:
        person_name: Full name of the person to search for
    """
    # Implementation
    return json.dumps(results)
```

**Difference**: LangChain auto-generates schema from docstring and types.

---

## Code Side-by-Side: Agent Loop

### SDK Approach
```python
def agent(query: str) -> str:
    messages = [{"role": "user", "content": query}]
    
    iteration = 0
    max_iterations = 10

    while iteration < max_iterations:
        iteration += 1
        
        # Call Claude
        response = client.messages.create(
            model="claude-haiku-4-5-20251001",
            max_tokens=4096,
            system=system_prompt,
            tools=TOOLS,
            messages=messages
        )

        # Check what Claude wants to do
        if response.stop_reason == "end_turn":
            # Extract final text
            for block in response.content:
                if block.type == "text":
                    return block.text

        elif response.stop_reason == "tool_use":
            # Execute tools
            tool_results = []
            for block in response.content:
                if block.type == "tool_use":
                    tool_result = execute_tool(block.name, block.input)
                    tool_results.append({
                        "type": "tool_result",
                        "tool_use_id": block.id,
                        "content": tool_result
                    })

            # Add to message history and continue
            messages.append({"role": "assistant", "content": response.content})
            messages.append({"role": "user", "content": tool_results})

    return "Max iterations reached"
```

### LangChain Approach
```python
def create_people_information_agent_langchain():
    llm = ChatAnthropic(model="claude-haiku-4-5-20251001")
    tools = [web_search, search_internal_db]
    
    # Framework handles the entire loop
    agent = create_react_agent(llm, tools, prompt=system_prompt)
    return agent

# Usage
agent = create_people_information_agent_langchain()
result = agent.invoke({"messages": [{"role": "user", "content": query}]})
```

**Difference**: SDK has explicit loop (~85 lines); LangChain abstracts it (1 line).

---

## Code Side-by-Side: Running a Query

### SDK Approach
```python
agent = create_people_information_agent()
response = agent("Who is Alice Johnson?")
print(response)
```

Agent function returns string directly.

### LangChain Approach
```python
agent = create_people_information_agent_langchain()
result = agent.invoke({"messages": [{"role": "user", "content": "Who is Alice Johnson?"}]})
response = result["messages"][-1].content
print(response)
```

Must extract response from structured result.

---

## Output Quality: Identical

For the query "Who is Alice Johnson?":

**SDK Output:**
```
Based on my search results, here's what I found about Alice Johnson:

## Internal Employee Profile
**Alice Johnson** is a **Senior Software Engineer** at our company:
- **Employee ID:** E001
- **Department:** Engineering
- **Location:** San Francisco, CA
...
```

**LangChain Output:**
```
Based on my search results, here's what I found about Alice Johnson:

## Internal Employee Profile
**Alice Johnson** is a **Senior Software Engineer** at our company:
- **Employee ID:** E001
- **Department:** Engineering
- **Location:** San Francisco, CA
...
```

✅ **Identical quality** - Both produce the same response.

---

## Debugging Comparison

### SDK Version - Easy to Debug
```
--- Agent Iteration 1 ---
Stop reason: tool_use
Tool called: search_internal_db
Tool input: {
  "person_name": "Alice Johnson"
}

📊 [TOOL] search_internal_db called with: person_name='Alice Johnson'
Tool result: {
  "status": "found",
  "count": 1,
  "employees": [...]
}

--- Agent Iteration 2 ---
Stop reason: tool_use
Tool called: web_search
Tool input: {
  "person_name": "Alice Johnson"
}

🔍 [TOOL] web_search called with: person_name='Alice Johnson'
Tool result: {
  "search results": [...]
}

--- Agent Iteration 3 ---
Stop reason: end_turn
```

✅ You see **every step**, **every decision**, **every tool call**.

### LangChain Version - Abstracted
```
📊 [TOOL] search_internal_db called with: person_name='Alice Johnson'
🔍 [TOOL] web_search called with: person_name='Alice Johnson'

✅ AGENT RESPONSE:
[Final response]
```

⚠️ You see the **tools called** but not the **agent's decision loop**.

---

## Customization Comparison

### SDK - Easy to Customize
```python
# Want to add custom logic between iterations?
while iteration < max_iterations:
    response = client.messages.create(...)
    
    # Add custom logging
    print(f"Agent decision: {response.stop_reason}")
    
    # Add custom filtering
    if response.stop_reason == "tool_use":
        for block in response.content:
            if block.name == "web_search":
                # Add special handling for web search
                pass
    
    # etc...
```

✅ Easy - you control the loop.

### LangChain - Harder to Customize
```python
# Want to add custom logic?
# Either:
# 1. Use callbacks/middleware (complex)
# 2. Subclass the agent (invasive)
# 3. Change framework configuration

# Framework doesn't expose the loop easily
```

⚠️ Harder - framework hides the loop.

---

## File Structure Comparison

### SDK Setup
```
agent.py (220 lines)
├── Tool definitions (TOOLS dict) - 20 lines
├── Tool implementation functions - 30 lines
├── create_people_information_agent() - 85 lines
│   └── Main agent loop
├── run_agent_query() - 30 lines
└── main() - 50 lines
```

### LangChain Setup
```
agent_langchain.py (110 lines)
├── Tool definitions (@tool decorators) - 10 lines
├── Tool implementation functions - 30 lines
├── create_people_information_agent_langchain() - 10 lines
│   └── Framework handles loop
├── run_agent_query_langchain() - 20 lines
└── main() - 40 lines
```

**50% less code with LangChain** (110 vs 220 lines).

---

## Decision Checklist

### Choose SDK if:
- [ ] You want to understand how agents work
- [ ] You're debugging agent behavior
- [ ] You need complete control
- [ ] You prefer minimal dependencies
- [ ] You have a simple use case
- [ ] Your team values transparency

### Choose LangChain if:
- [ ] You're building production systems
- [ ] Code conciseness matters
- [ ] You need ecosystem integrations
- [ ] Your team knows LangChain
- [ ] You plan to add memory/context
- [ ] Code maintenance is a concern

---

## The Bottom Line

Both approaches:
- ✅ Work perfectly
- ✅ Produce identical output
- ✅ Handle all test cases correctly
- ✅ Can be used in production

**SDK is better for learning**
**LangChain is better for scaling**

Neither is objectively "better" - it depends on your needs.
