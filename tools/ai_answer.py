from collections.abc import Generator
from typing import Any

from dify_plugin import Tool
from dify_plugin.entities.tool import ToolInvokeMessage

from utils.searlo import searlo_get, text_param

# The engines the Searlo API serves; Perplexity is switched off there.
ENGINES = ("chatgpt", "gemini", "copilot", "aimode", "grok")


class AiAnswerTool(Tool):
    """AI Answer: an AI answer engine's answer with the sources it cited."""

    def _invoke(self, tool_parameters: dict[str, Any]) -> Generator[ToolInvokeMessage, None, None]:
        query = text_param(tool_parameters.get("query"))
        if not query:
            raise ValueError("A question is required.")
        engine = (text_param(tool_parameters.get("engine")) or "chatgpt").lower()
        if engine not in ENGINES:
            raise ValueError(f"Unknown engine '{engine}'. Use one of: {', '.join(ENGINES)}.")
        body = searlo_get(
            self.runtime.credentials.get("api_key", ""),
            "/search/ai",
            {"q": query, "engine": engine},
            timeout=150,
        )
        answer = body.get("answerMarkdown") or body.get("answer") or ""
        yield self.create_text_message(answer)
        yield self.create_json_message(
            {
                "query": query,
                "engine": engine,
                "answer": answer,
                "citations": body.get("citations") or [],
                "sources": body.get("sources") or [],
            }
        )
