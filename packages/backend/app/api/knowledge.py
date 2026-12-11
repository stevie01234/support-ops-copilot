from uuid import UUID

from fastapi import APIRouter, Depends, Query
from pydantic import BaseModel
from sqlalchemy import select
from sqlmodel.ext.asyncio.session import AsyncSession

from app.db.session import get_session
from app.models.knowledge import KnowledgeArticle, KnowledgeChunk
from app.models.schemas import SearchResultDto
from app.services.embeddings import embed_texts

router = APIRouter(prefix="/knowledge", tags=["knowledge"])


@router.get("/search", response_model=list[SearchResultDto])
async def search_knowledge(
    q: str = Query(..., min_length=2, description="Search query"),
    category: str | None = Query(None, description="Optional category filter"),
    top_k: int = Query(5, ge=1, le=10),
    session: AsyncSession = Depends(get_session),
):
    # 1. Embed the query
    query_embedding = embed_texts([q])[0]

    # 2. Build the vector search query (cosine distance)
    # pgvector: <=> is cosine distance (lower is better)
    distance = KnowledgeChunk.embedding.cosine_distance(query_embedding)

    stmt = (
        select(KnowledgeChunk, KnowledgeArticle, distance.label("distance"))
        .join(KnowledgeArticle, KnowledgeChunk.article_id == KnowledgeArticle.id)
        .order_by(distance)
        .limit(top_k)
    )

    if category:
        stmt = stmt.where(KnowledgeArticle.category == category)

    result = await session.exec(stmt)
    rows = result.all()

    return [
        SearchResultDto(
            chunk_id=chunk.id,
            content=chunk.content,
            score=round(1 - float(distance), 4),  # convert distance → similarity
            article_id=article.id,
            article_title=article.title,
            category=article.category,
            source=article.source,
        )
        for chunk, article, distance in rows
    ]