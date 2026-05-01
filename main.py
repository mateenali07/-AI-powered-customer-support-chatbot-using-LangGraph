import os
from chatbot import app
from langchain_core.messages import HumanMessage
from dotenv import load_dotenv

load_dotenv()

def main():
    print("--- Professional Customer Support Agent (Returns) ---")
    print("Type 'exit' to quit.")
    
    # Check for API key
    if not os.getenv("GOOGLE_API_KEY") or os.getenv("GOOGLE_API_KEY") == "your_google_api_key_here":
        print("\nERROR: GOOGLE_API_KEY is not set in .env file.")
        print("Please update .env with your Gemini API key and restart.")
        return

    while True:
        user_input = input("\nYou: ")
        if user_input.lower() in ["exit", "quit", "q"]:
            print("Goodbye!")
            break
        
        # Initialize state
        initial_state = {
            "messages": [HumanMessage(content=user_input)],
            "order_id": "",
            "api_data": {},
            "next_step": ""
        }
        
        # Run graph
        # Note: In a real app with history, you'd pass the thread_id and maintain state
        # For this simple demo, we process each query as a start of a return request
        try:
            # For this simple demo, we use invoke to get the final result
            # In a streaming app, you'd iterate over the generator
            result = app.invoke(initial_state)
            
            # Print the last message from the assistant
            if result.get("messages"):
                last_msg = result['messages'][-1]
                content = last_msg.content
                
                # If content is a list (like in newer Gemini versions), extract the text part
                if isinstance(content, list):
                    text_parts = [part['text'] for part in content if isinstance(part, dict) and 'text' in part]
                    print(f"Agent: {' '.join(text_parts)}")
                else:
                    print(f"Agent: {content}")
            else:
                print("Agent: I'm sorry, I couldn't process that request.")
            
        except Exception as e:
            print(f"Error: {e}")

if __name__ == "__main__":
    main()
