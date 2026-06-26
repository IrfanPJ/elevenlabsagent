"""Tool registry: discovers and dispatches calls to registered `Tool`s."""
from __future__ import annotations

from app.core.exceptions import NotFoundError
from app.tools.base import Tool, ToolContext
from app.tools.book_appointment import BookAppointmentTool
from app.tools.cancel_appointment import CancelAppointmentTool
from app.tools.create_lead import CreateLeadTool
from app.tools.get_member import GetMemberTool
from app.tools.search_faq import SearchFAQTool
from app.tools.transfer_to_human import TransferToHumanTool


class ToolRegistry:
    """Holds all tools available to the conversational agent, keyed by name."""

    def __init__(self) -> None:
        self._tools: dict[str, Tool] = {}

    def register(self, tool: Tool) -> None:
        self._tools[tool.name] = tool

    def get(self, name: str) -> Tool:
        tool = self._tools.get(name)
        if tool is None:
            raise NotFoundError(f"Unknown tool '{name}'")
        return tool

    def list_names(self) -> list[str]:
        return sorted(self._tools.keys())

    async def dispatch(self, name: str, parameters: dict, context: ToolContext) -> dict:
        tool = self.get(name)
        return await tool.run(parameters, context)


def build_default_registry() -> ToolRegistry:
    registry = ToolRegistry()
    for tool in (
        GetMemberTool(),
        CreateLeadTool(),
        BookAppointmentTool(),
        CancelAppointmentTool(),
        SearchFAQTool(),
        TransferToHumanTool(),
    ):
        registry.register(tool)
    return registry
