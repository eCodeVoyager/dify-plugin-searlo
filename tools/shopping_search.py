from collections.abc import Generator
from typing import Any

from dify_plugin import Tool
from dify_plugin.entities.tool import ToolInvokeMessage

from utils.searlo import as_int, result_list, searlo_get, text_param

FIELDS = (
    "position",
    "title",
    "price",
    "originalPrice",
    "discount",
    "merchant",
    "shipping",
    "rating",
    "ratingCount",
    "link",
)


class ShoppingSearchTool(Tool):
    """Shopping Search tool for the Searlo API."""

    def _invoke(self, tool_parameters: dict[str, Any]) -> Generator[ToolInvokeMessage, None, None]:
        query = text_param(tool_parameters.get("query"))
        if not query:
            raise ValueError("A search query is required.")
        params = {
            "q": query,
            "limit": as_int(tool_parameters.get("num"), 20, 1, 55),
            "gl": text_param(tool_parameters.get("country")),
            "hl": text_param(tool_parameters.get("language")),
        }
        body = searlo_get(self.runtime.credentials.get("api_key", ""), "/search/shopping", params, timeout=60)
        yield self.create_json_message({"query": query, "results": result_list(body, "shopping", FIELDS)})
