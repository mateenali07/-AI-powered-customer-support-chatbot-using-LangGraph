import os
import requests
from typing import Annotated, TypedDict, List, Dict, Any
from langgraph.graph import StateGraph, START, END
from langgraph.graph.message import add_messages
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.messages import BaseMessage, HumanMessage, AIMessage, SystemMessage
from pydantic import BaseModel, Field
from dotenv import load_dotenv

load_dotenv()

# --- Configuration ---
API_URL = os.getenv("API_URL", "http://127.0.0.1:8000")
API_KEY = os.getenv("MOCK_API_KEY", "secret_api_key_123")
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")

if not GOOGLE_API_KEY:
    print("WARNING: GOOGLE_API_KEY not found in .env")

# Using gemini-3-flash-preview as it is confirmed available in this environment
llm = ChatGoogleGenerativeAI(model="gemini-3-flash-preview", google_api_key=GOOGLE_API_KEY)

# --- State Definition ---
class AgentState(TypedDict):
    messages: Annotated[List[BaseMessage], add_messages]
    order_id: str
    api_data: Dict[str, Any]
    next_step: str

# --- Extraction Schema ---
class ExtractionResult(BaseModel):
    intent: str = Field(description="The user's intent (e.g., return_request, other)")
    order_id: str = Field(description="The order ID if found, else empty string", default="")

# --- Nodes ---

def intent_detector(state: AgentState):
    """Detects intent and extracts order ID."""
    system_prompt = (
        "You are a professional customer support agent. "
        "Detect if the user wants to return a product. "
        "If they do, try to extract an order ID (e.g., ORD-123). "
        "Respond with the intent and order_id in JSON format."
    )
    
    # We use structured output for reliability
    structured_llm = llm.with_structured_output(ExtractionResult)
    
    # Get the last user message
    user_msg = state['messages'][-1].content
    result = structured_llm.invoke([SystemMessage(content=system_prompt), HumanMessage(content=user_msg)])
    
    next_step = "ask_for_info"
    if result.intent == "return_request":
        if result.order_id:
            next_step = "validate_api"
        else:
            next_step = "ask_for_order_id"
    else:
        next_step = "unsupported_intent"
        
    return {
        "order_id": result.order_id,
        "next_step": next_step
    }

def api_validator(state: AgentState):
    """Calls the external API to validate the order and eligibility."""
    order_id = state.get("order_id")
    headers = {"X-API-KEY": API_KEY}
    
    try:
        # First check order status
        response = requests.get(f"{API_URL}/orders/{order_id}", headers=headers)
        if response.status_code == 404:
            return {"api_data": {"error": "not_found"}, "next_step": "respond"}
        
        order_data = response.json()
        
        # Now simulate the return check
        # In a real app, we might call POST /returns here or later
        return {"api_data": order_data, "next_step": "respond"}
        
    except Exception as e:
        return {"api_data": {"error": "api_failure", "detail": str(e)}, "next_step": "respond"}

def responder(state: AgentState):
    """Generates the final response based on persona and API data."""
    api_data = state.get("api_data", {})
    order_id = state.get("order_id")
    next_step = state.get("next_step")
    
    system_message = (
        "Role: Customer Support Agent\n"
        "Tone: Professional and concise\n"
        "Behavior: Focus only on solving the user’s issue. Do not make up information. "
        "Always rely on API data before confirming anything."
    )
    
    prompt = ""
    if next_step == "ask_for_order_id":
        prompt = "The user wants to return something but didn't provide an order ID. Politely ask for it."
    elif next_step == "unsupported_intent":
        prompt = "The user is asking about something other than returns. Politely inform them that you are currently only trained to handle product returns."
    elif api_data.get("error") == "not_found":
        prompt = f"The order ID '{order_id}' was not found in our system. Inform the user professionally."
    elif api_data.get("error") == "api_failure":
        prompt = "There was a technical issue connecting to our systems. Apologize and ask them to try again later."
    else:
        # Check eligibility
        if api_data.get("return_eligible"):
            # Simulate refund confirm
            headers = {"X-API-KEY": API_KEY}
            try:
                api_response = requests.post(
                    f"{API_URL}/returns", 
                    json={"order_id": order_id, "reason": "Customer request via chat"}, 
                    headers=headers
                )
                if api_response.status_code == 200:
                    res_json = api_response.json()
                    prompt = f"The return for order {order_id} has been SUCCESSFULLY processed. {res_json.get('message')}"
                else:
                    prompt = f"The order {order_id} is eligible, but there was an error processing the return on our server. Please try again later."
            except Exception:
                prompt = f"The order {order_id} is eligible, but we encountered a connection issue while processing the return. Please try again later."
        else:
            prompt = f"The order {order_id} for {api_data['product']} is NOT ELIGIBLE for return. Reason: {api_data.get('reason', 'Policy violation')}. Inform the user clearly."

    response = llm.invoke([
        SystemMessage(content=system_message),
        state["messages"][-1], # User's context
        SystemMessage(content=f"INSTRUCTION: {prompt}")
    ])
    
    return {"messages": [response]}

# --- Graph Construction ---

workflow = StateGraph(AgentState)

workflow.add_node("intent_detector", intent_detector)
workflow.add_node("api_validator", api_validator)
workflow.add_node("responder", responder)

workflow.add_edge(START, "intent_detector")

def route_after_detection(state: AgentState):
    if state["next_step"] == "validate_api":
        return "api_validator"
    return "responder"

workflow.add_conditional_edges(
    "intent_detector",
    route_after_detection,
    {
        "api_validator": "api_validator",
        "responder": "responder"
    }
)

workflow.add_edge("api_validator", "responder")
workflow.add_edge("responder", END)

# Compile
app = workflow.compile()
