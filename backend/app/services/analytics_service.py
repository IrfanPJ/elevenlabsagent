from __future__ import annotations

from collections import defaultdict

from app.domain.enums import (
    AppointmentStatus,
    CallStatus,
    LeadStatus,
    ToolExecutionStatus,
)
from app.domain.schemas import AnalyticsOverview, TimeSeriesPoint
from app.repositories.base import (
    AppointmentRepository,
    CallRepository,
    LeadRepository,
    ToolExecutionRepository,
)


class AnalyticsService:
    def __init__(
        self,
        call_repo: CallRepository,
        lead_repo: LeadRepository,
        appointment_repo: AppointmentRepository,
        tool_exec_repo: ToolExecutionRepository,
    ) -> None:
        self._calls = call_repo
        self._leads = lead_repo
        self._appointments = appointment_repo
        self._tool_execs = tool_exec_repo

    async def overview(self) -> AnalyticsOverview:
        calls, total_calls = await self._calls.list(offset=0, limit=10_000)
        leads, total_leads = await self._leads.list(offset=0, limit=10_000)
        appointments, total_appointments = await self._appointments.list(offset=0, limit=10_000)
        tool_execs, total_tool_execs = await self._tool_execs.list(offset=0, limit=10_000)

        completed_calls = sum(1 for c in calls if c.status == CallStatus.COMPLETED)
        failed_calls = sum(1 for c in calls if c.status in (CallStatus.FAILED, CallStatus.NO_ANSWER, CallStatus.BUSY))
        durations = [c.duration_seconds for c in calls if c.duration_seconds is not None]
        avg_duration = sum(durations) / len(durations) if durations else 0.0

        converted_leads = sum(1 for lead in leads if lead.status == LeadStatus.CONVERTED)
        cancelled_appointments = sum(1 for a in appointments if a.status == AppointmentStatus.CANCELLED)

        successful_tools = sum(1 for t in tool_execs if t.status == ToolExecutionStatus.SUCCESS)
        success_rate = (successful_tools / total_tool_execs * 100) if total_tool_execs else 0.0

        return AnalyticsOverview(
            total_calls=total_calls,
            completed_calls=completed_calls,
            failed_calls=failed_calls,
            average_duration_seconds=round(avg_duration, 2),
            total_leads=total_leads,
            converted_leads=converted_leads,
            total_appointments=total_appointments,
            cancelled_appointments=cancelled_appointments,
            total_tool_executions=total_tool_execs,
            tool_success_rate=round(success_rate, 2),
        )

    async def time_series(self, *, days: int = 14) -> list[TimeSeriesPoint]:
        calls, _ = await self._calls.list(offset=0, limit=10_000)
        leads, _ = await self._leads.list(offset=0, limit=10_000)
        appointments, _ = await self._appointments.list(offset=0, limit=10_000)

        by_date: dict[str, dict[str, int]] = defaultdict(lambda: {"calls": 0, "leads": 0, "appointments": 0})
        for call in calls:
            by_date[call.started_at.date().isoformat()]["calls"] += 1
        for lead in leads:
            by_date[lead.created_at.date().isoformat()]["leads"] += 1
        for appt in appointments:
            by_date[appt.created_at.date().isoformat()]["appointments"] += 1

        sorted_dates = sorted(by_date.keys())[-days:]
        return [
            TimeSeriesPoint(date=date, calls=by_date[date]["calls"], leads=by_date[date]["leads"], appointments=by_date[date]["appointments"])
            for date in sorted_dates
        ]
