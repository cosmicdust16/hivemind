from langchain_core.messages import SystemMessage
from langchain_core.tools import tool
from langgraph.graph import START, MessagesState, StateGraph
from langgraph.prebuilt import ToolNode, tools_condition
from llm import get_llm
from rag import retrieve_chunks

#retrieval tool
@tool
def search_documents(query: str) -> str:
    """
    Search uploaded documents for information relevant to the user's question.
    Use this tool when the user asks about document content.
    """
    results = retrieve_chunks(query, k=4)
    if not results:
        return "No relevant information was found in the uploaded documents."
    context = ""
    for chunk in results:
        context += (
            f"\n[Page {chunk['page_number']}]\n"
            f"{chunk['content']}\n"
        )
    return context


#bind the tool
tools = [search_documents]
llm = get_llm()
llm_with_tools = llm.bind_tools(tools)


# chatbot node
def chatbot(state: MessagesState):
    system_message = SystemMessage(
        content="""
        You are an AI document assistant.
        Answer questions using information from uploaded documents.
        Instructions:
        1. Use the search_documents tool for questions about document content.
        2. You may answer greetings and general conversational messages
           without using the tool.
        3. Use only retrieved document information for document-specific facts.
        4. If the documents do not contain the answer, clearly say so.
        5. Include page references using [Page X].
        6. Use conversation history to understand follow-up questions.
        7. Do not invent information or page references.
        """
    )
    response = llm_with_tools.invoke(
        [system_message] + state["messages"]
    )
    return {"messages": [response]}

#build the graph
builder = StateGraph(MessagesState)
builder.add_node("chatbot", chatbot)
builder.add_node("tools", ToolNode(tools))

builder.add_edge(START, "chatbot")
builder.add_conditional_edges(
    "chatbot",
    tools_condition
)
builder.add_edge("tools", "chatbot")

#compile the graph
graph = builder.compile()
