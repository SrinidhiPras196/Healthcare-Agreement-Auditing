import json
import chromadb

from sentence_transformers import SentenceTransformer

def embed_contract():
    # -----------------------------
    # Load agreement chunks
    # -----------------------------

    with open("outputs/agreement_chunks.json", "r", encoding="utf-8") as file:
        agreement_chunks = json.load(file)


    # -----------------------------
    # Load embedding model
    # -----------------------------

    print("Loading embedding model...")

    model = SentenceTransformer("all-MiniLM-L6-v2")


    # -----------------------------
    # Create Chroma database
    # -----------------------------

    client = chromadb.PersistentClient(path="chroma_db")

    collection = client.get_or_create_collection(
        name="healthcare_agreement"
    )

    # -----------------------------
    # Embed and store each clause
    # -----------------------------

    print("Generating embeddings...\n")

    for chunk in agreement_chunks:

        embedding = model.encode(chunk["text"]).tolist()

        collection.add(
            ids=[chunk["chunk_id"]],
            documents=[chunk["text"]],
            embeddings=[embedding],
            metadatas=[
                {
                    "clause_number": chunk["clause_number"]
                }
            ]
        )

        print(f"Stored {chunk['chunk_id']}")


    print("\nEmbedding Complete!")
    print(f"Total clauses stored: {collection.count()}")

if __name__=="__main__":
    embed_contract()