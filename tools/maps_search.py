from collections.abc import Generator
from typing import Any

from dify_plugin import Tool
from dify_plugin.entities.tool import ToolInvokeMessage

from utils.searlo import as_int, result_list, searlo_get, text_param

FIELDS = (
    "position",
    "title",
    "address",
    "rating",
    "reviews",
    "price",
    "category",
    "phone",
    "website",
    "openState",
    "latitude",
    "longitude",
)


class MapsSearchTool(Tool):
    """Maps Search tool for the Searlo API."""

    def _invoke(self, tool_parameters: dict[str, Any]) -> Generator[ToolInvokeMessage, None, None]:
        query = text_param(tool_parameters.get("query"))
        if not query:
            raise ValueError("A search query is required.")
        params = {
            "q": query,
            "limit": as_int(tool_parameters.get("num"), 20, 1, 20),
            "gl": text_param(tool_parameters.get("country")),
            "hl": text_param(tool_parameters.get("language")),
            "page": as_int(tool_parameters.get("page"), 1, 1, 100),
        }
        body = searlo_get(self.runtime.credentials.get("api_key", ""), "/search/maps", params, timeout=60)
        yield self.create_json_message({"query": query, "results": result_list(body, "places", FIELDS)})
