"""
People Information Agent using LangChain and Claude.

This is the LangChain version - demonstrates the differences from using
the Anthropic SDK directly.
"""

import json
from langchain_anthropic import ChatAnthropic
from langchain_core.tools import tool
from langgraph.prebuilt import create_react_agent

from mock_data import search_employees, mock_web_search


# Define tools using LangChain's @tool decorator
@tool
def web_search(person_name: str, context: str = "") -> str:
    """
    Search the web for information about a person.

    Args:
        person_name: Full name of the person to search for
        context: Optional context like profession or role
    """
    print(f"\n🔍 [TOOL] web_search called with: person_name='{person_name}', context='{context}'")
    results = mock_web_search(person_name, context if context else None)
    return json.dumps(results, indent=2)


@tool
def search_internal_db(person_name: str, department: str = "", location: str = "") -> str:
    """
    Search the internal company database for employee information.

    Args:
        person_name: Name of the employee to find
        department: Optional department to filter by
        location: Optional office location to filter by
    """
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


def create_people_information_agent_langchain():
    """
    Create a People Information Agent using LangGraph (LangChain's newer framework).

    Returns:
        A compiled graph that handles tool calling automatically
    """
    # Initialize the LLM
    llm = ChatAnthropic(
        model="claude-haiku-4-5-20251001",
        temperature=0,
    )

    # Define tools
    tools = [web_search, search_internal_db]

    # Create the agent using LangGraph's ReAct agent
    # This is a higher-level abstraction than the raw SDK
    system_prompt = """You are a helpful People Information Assistant. Your job is to find and provide information about individuals from multiple sources.

When a user asks about someone, intelligently decide which tool(s) to use:
- For internal employees, use search_internal_db
- For public figures or unknown people, use web_search
- For comprehensive information, use both tools and combine the results

Always provide a clear, well-organized response combining information from the sources."""

    agent = create_react_agent(llm, tools, prompt=system_prompt)

    return agent


def run_agent_query_langchain(agent, query: str):
    """
    Run a query through the LangChain agent and display the response.

    Args:
        agent: The compiled graph
        query: The user's query about a person
    """
    print(f"\n{'='*70}")
    print(f"📋 USER QUERY: {query}")
    print(f"{'='*70}")

    try:
        # Run the agent
        result = agent.invoke({"messages": [{"role": "user", "content": query}]})

        # Extract the final message
        if "messages" in result and len(result["messages"]) > 0:
            final_message = result["messages"][-1]
            if hasattr(final_message, "content"):
                response = final_message.content
            else:
                response = str(final_message)

            print(f"\n✅ AGENT RESPONSE:")
            print(f"{'-'*70}")
            print(response)
            print(f"{'-'*70}\n")
        else:
            print("\n❌ No response generated")

    except Exception as e:
        print(f"\n❌ ERROR: {str(e)}")
        import traceback
        traceback.print_exc()


def main():
    """
    Main function to demonstrate the LangChain People Information Agent.
    """
    print("\n" + "="*70)
    print("🤖 PEOPLE INFORMATION AGENT - LANGCHAIN VERSION")
    print("="*70)

    # Create the agent
    print("\n⚙️  Initializing LangChain agent...")
    agent = create_people_information_agent_langchain()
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
        run_agent_query_langchain(agent, query)

    print("\n" + "="*70)
    print("✨ Demo completed!")
    print("="*70)


if __name__ == "__main__":
    main()
