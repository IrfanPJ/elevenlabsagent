from __future__ import annotations

from fastapi import APIRouter, Depends, Query

from app.api.deps import get_faq_service
from app.core.security import get_current_subject
from app.domain.mappers import faq_to_response
from app.domain.models import FAQEntry
from app.domain.schemas import CreateFAQRequest, FAQResponse, PaginatedResponse
from app.services.faq_service import FAQService

router = APIRouter(prefix="/faq", tags=["faq"], dependencies=[Depends(get_current_subject)])


@router.get("", response_model=PaginatedResponse[FAQResponse])
async def list_faqs(
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=50, ge=1, le=200),
    faq_service: FAQService = Depends(get_faq_service),
) -> PaginatedResponse[FAQResponse]:
    offset = (page - 1) * page_size
    entries, total = await faq_service.list_all(offset=offset, limit=page_size)
    return PaginatedResponse.create([faq_to_response(e) for e in entries], total, page, page_size)


@router.post("", response_model=FAQResponse, status_code=201)
async def create_faq(payload: CreateFAQRequest, faq_service: FAQService = Depends(get_faq_service)) -> FAQResponse:
    entry = await faq_service.create(FAQEntry(**payload.model_dump()))
    return faq_to_response(entry)
