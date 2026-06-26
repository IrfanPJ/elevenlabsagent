from __future__ import annotations

from fastapi import APIRouter, Depends, Query

from app.api.deps import get_appointment_service
from app.core.security import get_current_subject
from app.domain.enums import AppointmentStatus
from app.domain.mappers import appointment_to_response
from app.domain.schemas import (
    AppointmentResponse,
    BookAppointmentRequest,
    CancelAppointmentRequest,
    PaginatedResponse,
)
from app.services.appointment_service import AppointmentService

router = APIRouter(prefix="/appointments", tags=["appointments"], dependencies=[Depends(get_current_subject)])


@router.get("", response_model=PaginatedResponse[AppointmentResponse])
async def list_appointments(
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=200),
    status: AppointmentStatus | None = None,
    search: str | None = None,
    appointment_service: AppointmentService = Depends(get_appointment_service),
) -> PaginatedResponse[AppointmentResponse]:
    offset = (page - 1) * page_size
    appointments, total = await appointment_service.list_appointments(
        status=status, search=search, offset=offset, limit=page_size
    )
    return PaginatedResponse.create([appointment_to_response(a) for a in appointments], total, page, page_size)


@router.post("", response_model=AppointmentResponse, status_code=201)
async def book_appointment(
    payload: BookAppointmentRequest, appointment_service: AppointmentService = Depends(get_appointment_service)
) -> AppointmentResponse:
    appointment = await appointment_service.book_appointment(**payload.model_dump())
    return appointment_to_response(appointment)


@router.get("/{appointment_id}", response_model=AppointmentResponse)
async def get_appointment(
    appointment_id: str, appointment_service: AppointmentService = Depends(get_appointment_service)
) -> AppointmentResponse:
    appointment = await appointment_service.get(appointment_id)
    return appointment_to_response(appointment)


@router.post("/{appointment_id}/cancel", response_model=AppointmentResponse)
async def cancel_appointment(
    appointment_id: str,
    payload: CancelAppointmentRequest,
    appointment_service: AppointmentService = Depends(get_appointment_service),
) -> AppointmentResponse:
    appointment = await appointment_service.cancel_appointment(
        appointment_id=appointment_id, reason=payload.reason
    )
    return appointment_to_response(appointment)
