from fastapi import APIRouter, Depends, HTTPException

from app.api.deps import get_scoring_service
from app.models.scoring import ScoreFrameRequest, ScoreFrameResponse
from app.services.scoring_service import (
    ScoringService,
    TemplateLookupError,
    UpstreamScoringError,
)

router = APIRouter(tags=["scoring"])


@router.post("/score-frame", response_model=ScoreFrameResponse, response_model_by_alias=True)
async def score_frame(
    payload: ScoreFrameRequest,
    scoring_service: ScoringService = Depends(get_scoring_service),
) -> ScoreFrameResponse:
    try:
        return await scoring_service.score_frame(payload)
    except TemplateLookupError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except UpstreamScoringError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
