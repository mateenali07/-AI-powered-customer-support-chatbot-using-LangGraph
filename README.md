# AI-Powered Customer Support Chatbot (LangGraph)

A professional, AI-driven customer support agent designed to handle product return requests using **LangGraph**, **Gemini 1.5/3**, and **FastAPI**.

## Features
- **Intent Detection**: Automatically identifies if a user wants to return a product.
- **Order Validation**: Connects to a mock API to verify order details and eligibility.
- **Automated Processing**: Simulates refund processing for eligible orders.
- **Professional Persona**: Uses a concise and helpful support agent persona.
- **State Management**: Built with LangGraph for deterministic and reliable workflows.

## Setup
1. Clone the repository.
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Create a `.env` file with your Gemini API key:
   ```env
   GOOGLE_API_KEY=your_api_key_here
   ```
4. Run the API server:
   ```bash
   python api_server.py
   ```
5. Run the chatbot:
   ```bash
   python main.py
   ```

## Technologies
- **LangGraph** (State management)
- **LangChain** (LLM Framework)
- **Google Gemini** (Brain)
- **FastAPI** (Mock Backend)
