from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy import text
from typing import Annotated, List
from database import get_db, models, CandidateRecommendation

company_router = APIRouter(prefix="/company", tags=["company"])
db_dependency = Annotated[Session, Depends(get_db)]


@company_router.get("/get_candidates/{opportunity_id}", response_model=List[CandidateRecommendation])
async def get_candidates(opportunity_id: int, db: db_dependency, limit: int = 10):
    opportunity = db.query(models.Opportunity).filter(
        models.Opportunity.id == opportunity_id
    ).first()

    if not opportunity:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Opportunity with ID {opportunity_id} not found."
        )

    opportunity_embedding = opportunity.description_embedding
    if opportunity_embedding is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Description embedding is missing for opportunity ID {opportunity_id}. Cannot perform vector search."
        )

    distance_op = models.Users.profile_embedding.op(
        '<=>')(opportunity_embedding)
    similarity_score = (text("1") - distance_op).label("similarity_score")

    recommendations_query = (
        db.query(models.Users, similarity_score)
        .order_by(distance_op.asc())
        .limit(limit)
    )

    results = recommendations_query.all()

    recommendations = []
    for candidate, score in results:
        recommendations.append(
            CandidateRecommendation.model_validate(
                {**candidate.__dict__, "similarity_score": score}
            )
        )

    return recommendations
