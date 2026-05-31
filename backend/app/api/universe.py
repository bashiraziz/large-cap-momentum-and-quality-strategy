from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.config import get_settings
from app.db import get_db
from app.schemas import UniverseMembershipRead, UniverseSeedResponse
from app.services.universe_service import get_active_universe, seed_universe

router = APIRouter(prefix="/universe", tags=["universe"])


@router.get("", response_model=list[UniverseMembershipRead])
def list_universe(db: Session = Depends(get_db)) -> list[UniverseMembershipRead]:
    settings = get_settings()
    return [UniverseMembershipRead.model_validate(row) for row in get_active_universe(db, settings.default_universe)]


@router.post("/seed", response_model=UniverseSeedResponse)
def seed_universe_endpoint(db: Session = Depends(get_db)) -> UniverseSeedResponse:
    settings = get_settings()
    seeded_count = seed_universe(db, settings.default_universe)
    return UniverseSeedResponse(universe_name=settings.default_universe, seeded_count=seeded_count)

