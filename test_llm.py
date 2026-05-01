import os
from langchain_google_genai import ChatGoogleGenerativeAI
from dotenv import load_dotenv

load_dotenv()

def test_llm():
    api_key = os.getenv("GOOGLE_API_KEY")
    print(f"Testing LLM with key: {api_key[:5]}...")
    llm = ChatGoogleGenerativeAI(model="gemini-1.5-flash", google_api_key=api_key)
    try:
        response = llm.invoke("Hello")
        print(f"Response: {response.content}")
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    test_llm()
