from __future__ import annotations

from fastapi import APIRouter, Depends, Query

from app.api.deps import get_lead_service
from app.core.security import get_current_subject
from app.domain.enums import LeadStatus
from app.domain.mappers import lead_to_response
from app.domain.schemas import CreateLeadRequest, LeadResponse, PaginatedResponse, UpdateLeadRequest
from app.services.lead_service import LeadService

router = APIRouter(prefix="/leads", tags=["leads"], dependencies=[Depends(get_current_subject)])


@router.get("", response_model=PaginatedResponse[LeadResponse])
async def list_leads(
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=200),
    status: LeadStatus | None = None,
    search: str | None = None,
    lead_service: LeadService = Depends(get_lead_service),
) -> PaginatedResponse[LeadResponse]:
    offset = (page - 1) * page_size
    leads, total = await lead_service.list_leads(status=status, search=search, offset=offset, limit=page_size)
    return PaginatedResponse.create([lead_to_response(lead) for lead in leads], total, page, page_size)


@router.post("", response_model=LeadResponse, status_code=201)
async def create_lead(
    payload: CreateLeadRequest, lead_service: LeadService = Depends(get_lead_service)
) -> LeadResponse:
    lead = await lead_service.create_lead(**payload.model_dump())
    return lead_to_response(lead)


@router.get("/{lead_id}", response_model=LeadResponse)
async def get_lead(lead_id: str, lead_service: LeadService = Depends(get_lead_service)) -> LeadResponse:
    lead = await lead_service.get(lead_id)
    return lead_to_response(lead)


@router.patch("/{lead_id}", response_model=LeadResponse)
async def update_lead(
    lead_id: str, payload: UpdateLeadRequest, lead_service: LeadService = Depends(get_lead_service)
) -> LeadResponse:
    lead = await lead_service.get(lead_id)
    status = payload.status or lead.status
    lead = await lead_service.update_status(lead_id, status, payload.notes)
    return lead_to_response(lead)
