from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy import text
from typing import Annotated, List
from database import get_db, models, OpportunityRecommendation

candidate_router = APIRouter(prefix="/candidate", tags=["candidate"])
db_dependency = Annotated[Session, Depends(get_db)]


@candidate_router.get("/get_opportunity/{user_id}", response_model=List[OpportunityRecommendation])
async def get_opportunity(user_id: int, db: db_dependency, limit: int = 10):
    user = db.query(models.Users).filter(models.Users.id == user_id).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"User with ID {user_id} not found."
        )

    user_embedding = user.profile_embedding
    if user_embedding is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"User profile embedding is missing for user ID {user_id}. Cannot perform vector search."
        )

    distance_op = models.Opportunity.description_embedding.op(
        '<=>')(user_embedding)
    similarity_score = (text("1") - distance_op).label("similarity_score")

    recommendations_query = (
        db.query(models.Opportunity, similarity_score)
        .filter(models.Opportunity.is_active)
        .order_by(distance_op.asc())
        .limit(limit)
    )

    results = recommendations_query.all()

    recommendations = []
    for opportunity, score in results:
        recommendations.append(
            OpportunityRecommendation.model_validate(
                {**opportunity.__dict__, "similarity_score": score}
            )
        )

    return recommendations
