import chromadb
from chromadb.utils import embedding_functions
from sentence_transformers import SentenceTransformer
import uuid

client = chromadb.Client()
embedding_model = SentenceTransformer("all-MiniLM-L6-v2")
embedding_func = embedding_functions.SentenceTransformerEmbeddingFunction(model_name="all-MiniLM-L6-v2")

collection = client.get_or_create_collection(
    name="guardian_prompts",
    embedding_function=embedding_func
)

def add_to_vector_db(user_id, prompt, response):
    doc_id = str(uuid.uuid4())
    metadata = {
        "user_id": user_id,
        "response": response
    }
    collection.add(
        documents=[prompt],
        metadatas=[metadata],
        ids=[doc_id]
    )

def search_similar_prompts(user_id, query, top_k=5):
    results = collection.query(
        query_texts=[query],
        n_results=top_k,
        where={"user_id": user_id}
    )

    matches = []
    for doc, meta in zip(results["documents"][0], results["metadatas"][0]):
        matches.append({
            "prompt": doc,
            "response": meta["response"]
        })

    return matches