from collections.abc import Generator
from typing import Any

from dify_plugin import Tool
from dify_plugin.entities.tool import ToolInvokeMessage

from utils.searlo import as_int, result_list, searlo_get, text_param

# `domain` stands before `link`: a fresh link can be a redirect (`resolved` is
# false) that opens about three minutes after the search.
FIELDS = ("position", "title", "domain", "link", "resolved", "snippet", "date")


class WebSearchTool(Tool):
    """Web Search tool for the Searlo API."""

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
        body = searlo_get(self.runtime.credentials.get("api_key", ""), "/search/web", params, timeout=30)
        answer = {"query": query, "results": result_list(body, "organic", FIELDS)}
        # From when the redirect links open (ISO 8601, UTC); absent without one.
        if body.get("gotoResolveAfter"):
            answer["gotoResolveAfter"] = body["gotoResolveAfter"]
        yield self.create_json_message(answer)
