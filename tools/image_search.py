from collections.abc import Generator
from typing import Any

from dify_plugin import Tool
from dify_plugin.entities.tool import ToolInvokeMessage

from utils.searlo import as_int, result_list, searlo_get, text_param

FIELDS = ("position", "title", "imageUrl", "thumbnailUrl", "width", "height", "source", "sourceUrl")


class ImageSearchTool(Tool):
    """Image Search tool for the Searlo API."""

    def _invoke(self, tool_parameters: dict[str, Any]) -> Generator[ToolInvokeMessage, None, None]:
        query = text_param(tool_parameters.get("query"))
        if not query:
            raise ValueError("A search query is required.")
        params = {
            "q": query,
            "limit": as_int(tool_parameters.get("num"), 10, 1, 10),
            "gl": text_param(tool_parameters.get("country")),
            "hl": text_param(tool_parameters.get("language")),
            "page": as_int(tool_parameters.get("page"), 1, 1, 100000000),
        }
        body = searlo_get(self.runtime.credentials.get("api_key", ""), "/search/images", params, timeout=30)
        yield self.create_json_message({"query": query, "results": result_list(body, "images", FIELDS)})
