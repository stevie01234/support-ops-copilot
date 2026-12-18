from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from mcp_server.embeddings import embed_query


async def search_knowledge(
        session: AsyncSession,
        query: str,
        top_k: int = 5,
        category: str | None = None,
) -> list[dict]:
    if not query or not query.strip():
        return []

    top_k = max(1, min(top_k, 10))
    query_embeddings = embed_query(query.strip())

    # pg vector cosine distance operator: <=>
    sql = """
        SELECT
            kc.id AS chunk_id,
            kc.content,
            ka.id AS article_id,
            ka.title AS article_title,
            ka.category,
            ka.source,
            (kc.embedding <=> :embedding) AS distance
        FROM knowledge_chunk kc
        JOIN knowledge_article ka ON ka.id = kc.article_id
    """

    params: dict = {
        "embedding": str(query_embeddings),
        "top_k": top_k,
    }

    if category:
        sql += "WHERE ka.category = :category"
        params["category"] = category

    sql += """
        ORDER BY kc.embedding <=> :embedding
        LIMIT :top_k
    """

    result = await session.execute(text(sql), params)
    rows = result.mappings().all()

    return [
        {
            "chunk_id": str(row["chunk_id"]),
            "content": row["content"],
            "score": round(1 - float(row["distance"]), 4),
            "article_id": str(row["article_id"]),
            "article_title": row["article_title"],
            "category": row["category"],
            "source": row["source"],
        } for row in rows
    ]