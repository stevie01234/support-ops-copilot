from fastembed import TextEmbedding

_model: TextEmbedding | None = None

MODEL_NAME = "BAAI/bge-base-en-v1.5"
EMBEDDING_DIM = 768

def get_embedding_model() -> TextEmbedding:
    global _model
    if _model is None:
        _model = TextEmbedding(model_name=MODEL_NAME)
    
    return _model

def embed_texts(texts: list[str]) -> list[list[float]]:
    if not texts:
        return []

    model = get_embedding_model()
    embeddings = list(model.embed(texts))
    return [embedding.tolist() for embedding in embeddings]