from __future__ import annotations

from fastapi import APIRouter, Depends, Query

from app.api.deps import get_analytics_service
from app.core.security import get_current_subject
from app.domain.schemas import AnalyticsOverview, AnalyticsTimeSeries
from app.services.analytics_service import AnalyticsService

router = APIRouter(prefix="/analytics", tags=["analytics"], dependencies=[Depends(get_current_subject)])


@router.get("/overview", response_model=AnalyticsOverview)
async def get_overview(analytics_service: AnalyticsService = Depends(get_analytics_service)) -> AnalyticsOverview:
    return await analytics_service.overview()


@router.get("/time-series", response_model=AnalyticsTimeSeries)
async def get_time_series(
    days: int = Query(default=14, ge=1, le=90),
    analytics_service: AnalyticsService = Depends(get_analytics_service),
) -> AnalyticsTimeSeries:
    points = await analytics_service.time_series(days=days)
    return AnalyticsTimeSeries(points=points)
