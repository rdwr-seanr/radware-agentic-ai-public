from sentence_transformers import SentenceTransformer
import faiss
import pickle
import os

MODEL_NAME = "intfloat/e5-small-v2"
INDEX_PATH = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "mcp_server", "knowledge_base.pkl"))


def initialize_index(documents: list[str]):
    model = SentenceTransformer(MODEL_NAME)
    embeddings = model.encode(documents)
    dimension = embeddings.shape[1]
    index = faiss.IndexFlatL2(dimension)
    index.add(embeddings)

    with open(INDEX_PATH, "wb") as f:
        pickle.dump((index, documents), f)

def retrieve_knowledge(query: str, top_k: int = 1) -> list[str]:
    try:
        if not os.path.exists(INDEX_PATH):
            return ["[RAG error] Knowledge index not found. Please initialize it."]

        with open(INDEX_PATH, "rb") as f:
            index, documents = pickle.load(f)

        model = SentenceTransformer(MODEL_NAME)
        query_embedding = model.encode([f"query: {query}"])
        scores, indices = index.search(query_embedding, top_k)

        good_documents = []
        for idx, score in zip(indices[0], scores[0]):
            if score < 1e5:
                good_documents.append(documents[idx])

        return good_documents
    except Exception as e:
        return [f"[RAG error] {str(e)}"]
