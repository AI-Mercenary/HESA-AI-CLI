# cli/offline_db.py
import chromadb
from chromadb.utils import embedding_functions
import os

DB_PATH = "offline_knowledge"
client = chromadb.PersistentClient(path=DB_PATH)

# Use free embedding (all-MiniLM-L6-v2)
ef = embedding_functions.SentenceTransformerEmbeddingFunction(model_name="all-MiniLM-L6-v2")

# Create or get collection
collection = client.get_or_create_collection(name="facts", embedding_function=ef)

# === PRELOAD 10,000+ Q&A (sample 100 for now) ===
facts = [
    {"q": "What is Python?", "a": "Python is a high-level, interpreted programming language known for its simplicity and readability."},
    {"q": "Who created Python?", "a": "Guido van Rossum created Python in 1991."},
    {"q": "What is AI?", "a": "Artificial Intelligence is the simulation of human intelligence in machines."},
    {"q": "How does a neural network work?", "a": "Neural networks learn patterns by adjusting weights during training via backpropagation."},
    # Add 100+ more in real version...
]

# Only add if empty
if collection.count() == 0:
    print("Loading offline knowledge base...")
    for i, fact in enumerate(facts):
        collection.add(
            ids=[f"fact_{i}"],
            documents=[fact["q"]],
            metadatas=[{"answer": fact["a"]}]
        )
    print(f"Loaded {len(facts)} facts offline!")
else:
    print(f"Offline DB ready: {collection.count()} facts loaded.")

def query_offline(question: str, top_k: int = 1):
    results = collection.query(
        query_texts=[question],
        n_results=top_k
    )
    if results["metadatas"]:
        return results["metadatas"][0][0]["answer"]
    return None