"""
People Information Agent using Claude API.

This agent intelligently searches for information about individuals using
both web search and internal database sources.
"""

import json
from anthropic import Anthropic

from mock_data import search_employees, mock_web_search


# Tool definitions for Claude
TOOLS = [
    {
        "name": "web_search",
        "description": "Search the web for information about a person",
        "input_schema": {
            "type": "object",
            "properties": {
                "person_name": {
                    "type": "string",
                    "description": "Full name of the person to search for"
                },
                "context": {
                    "type": "string",
                    "description": "Optional context like profession or role (e.g., 'software engineer', 'author')"
                }
            },
            "required": ["person_name"]
        }
    },
    {
        "name": "search_internal_db",
        "description": "Search the internal company database for employee information",
        "input_schema": {
            "type": "object",
            "properties": {
                "person_name": {
                    "type": "string",
                    "description": "Name of the employee to find"
                },
                "department": {
                    "type": "string",
                    "description": "Optional department to filter by (e.g., 'Engineering', 'Product')"
                },
                "location": {
                    "type": "string",
                    "description": "Optional office location to filter by (e.g., 'San Francisco, CA')"
                }
            },
            "required": ["person_name"]
        }
    }
]


def web_search(person_name: str, context: str = "") -> str:
    """Execute web search for a person."""
    print(f"\n🔍 [TOOL] web_search called with: person_name='{person_name}', context='{context}'")
    results = mock_web_search(person_name, context if context else None)
    return json.dumps(results, indent=2)


def search_internal_db(person_name: str, department: str = "", location: str = "") -> str:
    """Execute internal database search for an employee."""
    print(f"\n📊 [TOOL] search_internal_db called with: person_name='{person_name}', department='{department}', location='{location}'")

    employees = search_employees(
        name=person_name,
        department=department if department else None,
        location=location if location else None
    )

    if not employees:
        return json.dumps({
            "status": "not_found",
            "message": f"No employees found matching: name='{person_name}'" +
                      (f", department='{department}'" if department else "") +
                      (f", location='{location}'" if location else "")
        })

    results = {
        "status": "found",
        "count": len(employees),
        "employees": []
    }

    for emp in employees:
        results["employees"].append({
            "id": emp["id"],
            "name": emp["name"],
            "title": emp["title"],
            "department": emp["department"],
            "email": emp["email"],
            "phone": emp["phone"],
            "location": emp["location"],
            "years_at_company": emp["years_at_company"],
            "reports_to": emp["reports_to"],
            "skills": emp["skills"]
        })

    return json.dumps(results, indent=2)


def execute_tool(tool_name: str, tool_input: dict) -> str:
    """Execute a tool based on its name."""
    if tool_name == "web_search":
        return web_search(
            person_name=tool_input.get("person_name", ""),
            context=tool_input.get("context", "")
        )
    elif tool_name == "search_internal_db":
        return search_internal_db(
            person_name=tool_input.get("person_name", ""),
            department=tool_input.get("department", ""),
            location=tool_input.get("location", "")
        )
    else:
        return json.dumps({"error": f"Unknown tool: {tool_name}"})


def create_people_information_agent():
    """
    Create and return a People Information Agent using Claude.

    Returns:
        A function that takes a query and returns an agent response
    """
    client = Anthropic()

    def agent(query: str) -> str:
        """Run the agent with a user query."""
        messages: list = [
            {
                "role": "user",
                "content": query
            }
        ]

        system_prompt = """You are a helpful People Information Assistant. Your job is to find and provide
information about individuals from multiple sources.

You have access to two tools:
1. web_search: Search the internet for public information about a person
2. search_internal_db: Search the internal company database for employee information

When a user asks about someone, intelligently decide which tool(s) to use:
- For internal employees, use search_internal_db
- For public figures or unknown people, use web_search
- For comprehensive information, use both tools and combine the results

Always provide a clear, well-organized response combining information from the sources."""

        iteration = 0
        max_iterations = 10

        while iteration < max_iterations:
            iteration += 1
            print(f"\n--- Agent Iteration {iteration} ---")

            # Call Claude with tools
            response = client.messages.create(
                model="claude-haiku-4-5-20251001",
                max_tokens=4096,
                system=system_prompt,
                tools=TOOLS,  # type: ignore
                messages=messages  # type: ignore
            )

            print(f"Stop reason: {response.stop_reason}")

            # Check if we're done
            if response.stop_reason == "end_turn":
                # Extract the final text response
                for block in response.content:
                    if block.type == "text":
                        return block.text
                return "No response generated"

            # Process tool use
            if response.stop_reason == "tool_use":
                # Find tool use blocks
                tool_results: list = []

                for block in response.content:
                    if block.type == "tool_use":
                        tool_name = block.name
                        tool_input = block.input

                        print(f"Tool called: {tool_name}")
                        print(f"Tool input: {json.dumps(tool_input, indent=2)}")

                        # Execute the tool
                        tool_result = execute_tool(tool_name, tool_input)
                        print(f"Tool result: {tool_result}")

                        tool_results.append({
                            "type": "tool_result",
                            "tool_use_id": block.id,
                            "content": tool_result
                        })

                # Add assistant response to messages
                messages.append({"role": "assistant", "content": response.content})  # type: ignore
                # Add tool results as user message
                messages.append({"role": "user", "content": tool_results})  # type: ignore
            else:
                # Unexpected stop reason
                break

        return "Agent reached max iterations without a final response"

    return agent


def run_agent_query(agent, query: str):
    """
    Run a query through the agent and display the response.

    Args:
        agent: The configured agent function
        query: The user's query about a person
    """
    print(f"\n{'='*70}")
    print(f"📋 USER QUERY: {query}")
    print(f"{'='*70}")

    try:
        # Run the agent
        response = agent(query)

        print(f"\n✅ AGENT RESPONSE:")
        print(f"{'-'*70}")
        print(response)
        print(f"{'-'*70}\n")

    except Exception as e:
        print(f"\n❌ ERROR: {str(e)}")
        import traceback
        traceback.print_exc()


def main():
    """
    Main function to demonstrate the People Information Agent.
    """
    print("\n" + "="*70)
    print("🤖 PEOPLE INFORMATION AGENT - DEMO")
    print("="*70)

    # Create the agent
    print("\n⚙️  Initializing agent...")
    agent = create_people_information_agent()
    print("✅ Agent initialized successfully!")

    # Test queries
    test_queries = [
        "Who is Alice Johnson?",
        "Tell me about Bob Smith from our Engineering department",
        "Can you find information about Sarah Chen? I think she might be our CTO.",
        "Search for someone named Emma Davis",
    ]

    # Run test queries
    for query in test_queries:
        run_agent_query(agent, query)

    print("\n" + "="*70)
    print("✨ Demo completed!")
    print("="*70)


if __name__ == "__main__":
    main()
