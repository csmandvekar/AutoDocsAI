import os
import google.generativeai as genai
from dotenv import load_dotenv

load_dotenv()

GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")

if not GOOGLE_API_KEY:
    raise ValueError("Google API Key not found in environment variables.")

genai.configure(api_key=GOOGLE_API_KEY)

def get_embedding(text: str):
    result = genai.embed_content(
        model="models/text-embedding-004",
        content=text,
        task_type="retrieval_document",
        title="Embedding of code chunk"
    )
    return result['embedding']

def get_llm():
    return genai.GenerativeModel('gemini-1.5-pro-latest')
