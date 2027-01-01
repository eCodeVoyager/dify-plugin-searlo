import re
from collections.abc import Generator
from typing import Any

from dify_plugin import Tool
from dify_plugin.entities.tool import ToolInvokeMessage

from utils.searlo import as_int, result_list, searlo_get, text_param

# The results page gives each organic result's address as `url` (not `link`).
ORGANIC_FIELDS = ("position", "title", "domain", "url", "resolved", "snippet", "date")
COUNTRY = re.compile(r"^[a-z]{2}$")


def as_bool(value: Any, default: bool) -> bool:
    """Read a boolean tool parameter, which Dify may pass as a string."""
    if value is None or value == "":
        return default
    if isinstance(value, str):
        return value.strip().lower() not in ("false", "0", "no", "off")
    return bool(value)


class ResultsPageTool(Tool):
    """Results Page: the full results page for a query."""

    def _invoke(self, tool_parameters: dict[str, Any]) -> Generator[ToolInvokeMessage, None, None]:
        query = text_param(tool_parameters.get("query"))
        if not query:
            raise ValueError("A search query is required.")
        country = (text_param(tool_parameters.get("country")) or "").lower() or None
        if country and not COUNTRY.match(country):
            raise ValueError("Country must be a two-letter code such as us or de. City and state are not available.")
        language = text_param(tool_parameters.get("language"))
        include_overview = as_bool(tool_parameters.get("include_ai_overview"), True)
        params = {
            "q": query,
            "gl": country,
            "hl": language.lower() if language else None,
            "page": as_int(tool_parameters.get("page"), 1, 1, 100),
            # On by default on the API; sent only to switch it off.
            "aioverview": None if include_overview else "false",
        }
        body = searlo_get(self.runtime.credentials.get("api_key", ""), "/search/serp", params, timeout=120)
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
