import asyncio
import os
from typing import TypedDict, Annotated

from dotenv import load_dotenv
from langchain_groq import ChatGroq
from langchain_mcp_adapters.client import MultiServerMCPClient

from langgraph.graph import StateGraph, START, add_messages
from langgraph.prebuilt import ToolNode, tools_condition

load_dotenv()

GROQ_API_KEY = os.getenv("GROQ_API_KEY")

# Define State
class State(TypedDict):
    messages: Annotated[list, add_messages]

# Initialize LLM
llm = ChatGroq(
    model="llama-3.3-70b-versatile",
    api_key=GROQ_API_KEY
)

async def main():

    # Connect to MCP Server
    client = MultiServerMCPClient(
        {
            "student_server": {
                "command": "python",
                "args": ["mcp_server.py"],
                "transport": "stdio",
            }
        }
    )

    # Load MCP Tools
    tools = await client.get_tools()

    print("Loaded Tools:")
    print(tools)

    # Bind tools to LLM
    llm_with_tools = llm.bind_tools(tools)

    # Chatbot Node
    def chatbot(state: State):
        response = llm_with_tools.invoke(state["messages"])

        return {
            "messages": [response]
        }

    # Build Graph
    graph = StateGraph(State)

    graph.add_node("chatbot", chatbot)
    graph.add_node("tools", ToolNode(tools))

    graph.add_edge(START, "chatbot")

    graph.add_conditional_edges(
        "chatbot",
        tools_condition
    )

    graph.add_edge("tools", "chatbot")

    # Compile Agent
    agent = graph.compile()

    while True:
        user_query = input("Enter your query : ")
        # Invoke Agent
        result = await agent.ainvoke(
            {
                "messages": [
                    (
                        "user",
                        user_query
                    )
                ]
            }
        )

        print("\nFinal Response:")
        print(result["messages"][-1].content)


# Jupyter Notebook
if __name__ == "__main__":
    asyncio.run(main())
