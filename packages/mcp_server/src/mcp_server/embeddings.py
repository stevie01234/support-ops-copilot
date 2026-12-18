from fastembed import TextEmbedding

_model: TextEmbedding | None = None

MODEL_NAME = "BAAI/bge-base-en-v1.5"


def get_embeddings() -> TextEmbedding:
    global _model
    if _model is None:
        _model = TextEmbedding(model_name=MODEL_NAME)
    return _model


def embed_query(text: str) -> list[float]:
    model = get_embeddings()
    vectors = list(model.embed(text))
    return vectors[0].tolist()