import os
from chatbot import app
from langchain_core.messages import HumanMessage
from dotenv import load_dotenv

load_dotenv()

def test_chatbot():
    print("--- Testing Chatbot Logic ---")
    
    test_queries = [
        "I want to return my order ORD-101",
        "Can I return ORD-102?",
        "What is the weather today?",
        "I need help with return but I don't have my order ID"
    ]
    
    for query in test_queries:
        print(f"\nUser: {query}")
        initial_state = {
            "messages": [HumanMessage(content=query)],
            "order_id": "",
            "api_data": {},
            "next_step": ""
        }
        
        try:
            result = app.invoke(initial_state)
            print(f"Agent: {result['messages'][-1].content}")
        except Exception as e:
            print(f"Error: {e}")

if __name__ == "__main__":
    test_chatbot()
