import os
import chromadb
from dotenv import load_dotenv
from google import genai
from sentence_transformers import SentenceTransformer

load_dotenv()

# -----------------------------
# Gemini Client
# -----------------------------

api_key = os.getenv("GEMINI_API_KEY")

gemini_client = genai.Client(api_key=api_key)

# -----------------------------
# Embedding Model
# -----------------------------

embedding_model = SentenceTransformer(
    "all-MiniLM-L6-v2"
)

# -----------------------------
# ChromaDB
# -----------------------------

db_client = chromadb.PersistentClient(
    path="chroma_db"
)

collection = db_client.get_collection(
    "healthcare_agreement"
)