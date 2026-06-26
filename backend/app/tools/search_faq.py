from __future__ import annotations

from typing import Any

from app.core.exceptions import ValidationFailedError
from app.tools.base import Tool, ToolContext


class SearchFAQTool(Tool):
    name = "search_faq"
    description = "Search the knowledge base for an answer to a customer question."

    async def run(self, parameters: dict[str, Any], context: ToolContext) -> dict[str, Any]:
        query = parameters.get("query")
        if not query:
            raise ValidationFailedError("'query' is required to search the FAQ knowledge base")

        results = await context.faq_service.search(query, limit=int(parameters.get("limit", 3)))
        if not results:
            return {"found": False, "message": "No matching FAQ entry was found."}

        return {
            "found": True,
            "results": [{"question": r.question, "answer": r.answer, "category": r.category} for r in results],
        }
