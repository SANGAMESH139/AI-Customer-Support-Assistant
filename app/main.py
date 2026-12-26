
import os

from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.messages import SystemMessage, HumanMessage

# Load environment variables from .env
load_dotenv()

# Get Gemini API key
api_key = os.getenv("GOOGLE_API_KEY")

if not api_key:
    raise ValueError( 
        "GOOGLE_API_KEY is missing. Please check your .env file."
    )

# Initialize Gemini model
llm = ChatGoogleGenerativeAI(
    model=os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite"),
    google_api_key=api_key
)

# Customer support system prompt
system_prompt = """
You are an AI-powered customer support assistant.

Your responsibilities:
1. Help customers with their questions.
2. Give clear and simple answers.
3. Be polite and professional.
4. Never invent company policies or information.
5. If you don't know an answer, say so honestly.

You are currently operating in basic chatbot mode.
You will use company knowledge-base documents in the RAG stage.
"""

# Customer question
user_question = "How can I reset my account password?"

# Send messages to Gemini
messages = [
    SystemMessage(content=system_prompt),
    HumanMessage(content=user_question)
]

response = llm.invoke(messages)

# Extract and display response
if isinstance(response.content, list):
    answer = "".join(
        block["text"]
        for block in response.content
        if block.get("type") == "text"
    )
else:
    answer = response.content

# Display response
print("\nAI CUSTOMER SUPPORT ASSISTANT")
print("-" * 40)
print("Customer:", user_question)
print("\nAssistant:", answer)
print("-" * 40)