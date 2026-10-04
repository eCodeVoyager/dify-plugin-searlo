from collections.abc import Generator
from typing import Any

from dify_plugin import Tool
from dify_plugin.entities.tool import ToolInvokeMessage

from utils.searlo import as_int, result_list, searlo_get, text_param

ORGANIC_FIELDS = ("position", "title", "link", "snippet", "date")


class ResultsPageTool(Tool):
    """Results Page: the full results page for a query. 3 credits per page."""

    def _invoke(self, tool_parameters: dict[str, Any]) -> Generator[ToolInvokeMessage, None, None]:
        query = text_param(tool_parameters.get("query"))
        if not query:
            raise ValueError("A search query is required.")
        country = text_param(tool_parameters.get("country"))
        language = text_param(tool_parameters.get("language"))
        params = {
            "q": query,
            "gl": country.lower() if country else None,
            "hl": language.lower() if language else None,
            "device": text_param(tool_parameters.get("device")),
            "page": as_int(tool_parameters.get("page"), 1, 1, 100),
        }
        body = searlo_get(self.runtime.credentials.get("api_key", ""), "/search/serp", params, timeout=90)
        yield self.create_json_message(
            {
                "query": query,
                "organic": result_list(body, "organic", ORGANIC_FIELDS),
                "aiOverview": body.get("aioverview"),
                "ads": body.get("ads") or [],
                "peopleAlsoAsk": body.get("peopleAlsoAsk") or [],
                "relatedSearches": body.get("relatedSearches") or [],
                "videos": body.get("videos") or [],
                "knowledgeGraph": body.get("knowledgeGraph"),
            }
        )
