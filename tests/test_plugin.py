"""Tests for the Searlo Dify plugin. Every HTTP call is mocked with respx."""

from pathlib import Path

import httpx
import pytest
import respx
import yaml
from dify_plugin import Tool, ToolProvider
from dify_plugin.core.entities.plugin.setup import PluginConfiguration
from dify_plugin.core.utils.class_loader import load_single_subclass_from_source
from dify_plugin.entities.tool import ToolConfiguration, ToolInvokeMessage, ToolProviderConfiguration
from dify_plugin.errors.tool import ToolProviderCredentialValidationError

ROOT = Path(__file__).resolve().parents[1]
BASE = "https://api.searlo.tech/api/v1"
TOOL_NAMES = [
    "web_search",
    "news_search",
    "image_search",
    "maps_search",
    "shopping_search",
    "results_page",
    "ai_answer",
]


def load_yaml(relative: str) -> dict:
    return yaml.safe_load((ROOT / relative).read_text(encoding="utf-8"))


def load_tool(name: str) -> type[Tool]:
    return load_single_subclass_from_source(
        module_name=f"tools.{name}", script_path=str(ROOT / "tools" / f"{name}.py"), parent_type=Tool
    )


def run(name: str, params: dict, api_key: str = "sk_test") -> list[ToolInvokeMessage]:
    tool = load_tool(name).from_credentials({"api_key": api_key})
    return list(tool.invoke(params))


def json_of(messages: list[ToolInvokeMessage]) -> dict:
    found = [m for m in messages if m.type == ToolInvokeMessage.MessageType.JSON]
    assert len(found) == 1
    return found[0].message.json_object


@pytest.fixture
def api():
    with respx.mock(base_url=BASE, assert_all_called=False) as router:
        yield router


# ---------------------------------------------------------------- definitions


def test_manifest_is_valid_and_complete() -> None:
    data = load_yaml("manifest.yaml")
    config = PluginConfiguration.model_validate(data)
    assert config.name == "searlo"
    assert config.author == "searlo"
    assert data["privacy"] == "PRIVACY.md" and (ROOT / "PRIVACY.md").is_file()
    assert data["repo"].startswith("https://github.com/")
    assert data["contact"] == "hello@searlo.tech"
    assert (ROOT / "_assets" / data["icon"]).is_file()
    assert (ROOT / "_assets" / data["icon_dark"]).is_file()


@pytest.mark.parametrize("name", TOOL_NAMES)
def test_tool_yaml_is_valid(name: str) -> None:
    config = ToolConfiguration.model_validate(load_yaml(f"tools/{name}.yaml"))
    assert config.identity.name == name
    assert config.extra.python.source == f"tools/{name}.py"
    assert config.description.llm
    assert any(p.name == "query" and p.required for p in config.parameters)


def test_provider_yaml_is_valid_and_lists_every_tool(monkeypatch: pytest.MonkeyPatch) -> None:
    data = load_yaml("provider/searlo.yaml")
    assert data["tools"] == [f"tools/{n}.yaml" for n in TOOL_NAMES]
    monkeypatch.chdir(ROOT)  # the SDK reads each listed tool file itself
    config = ToolProviderConfiguration.model_validate(data)
    assert [c.name for c in config.credentials_schema] == ["api_key"]
    assert len(config.tools) == 7


@pytest.mark.parametrize("name", TOOL_NAMES)
def test_each_tool_module_has_exactly_one_tool_class(name: str) -> None:
    assert issubclass(load_tool(name), Tool)


# ---------------------------------------------------------------- provider


def load_provider() -> ToolProvider:
    cls = load_single_subclass_from_source(
        module_name="provider.searlo", script_path=str(ROOT / "provider" / "searlo.py"), parent_type=ToolProvider
    )
    return cls()


def test_credentials_are_checked_against_the_free_balance_endpoint(api) -> None:
    route = api.get("/credit/balance").respond(json={"success": True, "data": {"balance": 3000}})
    load_provider().validate_credentials({"api_key": "sk_good"})
    assert route.calls.last.request.headers["x-api-key"] == "sk_good"


def test_bad_credentials_are_refused(api) -> None:
    api.get("/credit/balance").respond(401, json={"success": False, "message": "Unauthorized"})
    with pytest.raises(ToolProviderCredentialValidationError, match="Invalid or missing Searlo API key"):
        load_provider().validate_credentials({"api_key": "sk_bad"})


def test_missing_credentials_are_refused_without_a_request(api) -> None:
    route = api.get("/credit/balance").respond(json={})
    with pytest.raises(ToolProviderCredentialValidationError):
        load_provider().validate_credentials({})
    assert not route.called


# ---------------------------------------------------------------- tools


def test_web_search(api) -> None:
    route = api.get("/search/web").respond(
        json={
            "organic": [
                {
                    "position": 1,
                    "title": "Best CRMs",
                    "link": "https://example.com/crm",
                    "snippet": "Compared.",
                    "favicon": "https://example.com/f.ico",
                    "domain": "example.com",
                    "date": "2026-09-12",
                }
            ],
            "credits": 1,
        }
    )
    out = json_of(run("web_search", {"query": "best crm", "num": 5, "country": "us", "language": "en", "page": 2}))
    request = route.calls.last.request
    assert request.headers["x-api-key"] == "sk_test"
    assert dict(request.url.params) == {"q": "best crm", "limit": "5", "gl": "us", "hl": "en", "page": "2"}
    assert out == {
        "query": "best crm",
        "results": [
            {
                "position": 1,
                "title": "Best CRMs",
                "domain": "example.com",
                "link": "https://example.com/crm",
                "snippet": "Compared.",
                "date": "2026-09-12",
            }
        ],
    }


def test_web_search_names_the_site_of_a_redirect_result(api) -> None:
    link = "https://www.google.com/goto?url=a"
    row = {
        "position": 1,
        "title": "T",
        "link": link,
        "redirectUrl": link,
        "resolved": False,
        "domain": "www.example.com",
    }
    api.get("/search/web").respond(json={"organic": [row], "gotoResolveAfter": "2027-01-01T12:02:30.000Z"})
    out = json_of(run("web_search", {"query": "q"}))
    assert out["gotoResolveAfter"] == "2027-01-01T12:02:30.000Z"
    item = out["results"][0]
    assert item == {"position": 1, "title": "T", "domain": "www.example.com", "link": link, "resolved": False}
    assert list(item).index("domain") < list(item).index("link")


def test_defaults_and_empty_options_are_not_sent(api) -> None:
    route = api.get("/search/web").respond(json={"organic": []})
    out = json_of(run("web_search", {"query": "q", "country": "", "language": None}))
    assert dict(route.calls.last.request.url.params) == {"q": "q", "limit": "10", "page": "1"}
    assert out == {"query": "q", "results": []}


@pytest.mark.parametrize(
    ("name", "path", "key", "num", "sent"),
    [
        ("news_search", "/search/news", "news", 50, "10"),
        ("image_search", "/search/images", "images", 50, "10"),
        ("maps_search", "/search/maps", "places", 50, "20"),
        ("shopping_search", "/search/shopping", "shopping", 500, "55"),
    ],
)
def test_search_tools_cap_the_result_count(api, name, path, key, num, sent) -> None:
    route = api.get(path).respond(json={key: [{"position": 1, "title": "A"}]})
    out = json_of(run(name, {"query": "q", "num": num}))
    assert route.calls.last.request.url.params["limit"] == sent
    assert out["results"] == [{"position": 1, "title": "A"}]


def test_maps_search_fields(api) -> None:
    api.get("/search/maps").respond(
        json={
            "places": [
                {
                    "position": 1,
                    "title": "Example Coffee",
                    "address": "100 Congress Ave",
                    "rating": 4.7,
                    "reviews": 1290,
                    "category": "Coffee shop",
                    "phone": "+1 512-555-0100",
                    "website": "https://examplecoffee.com",
                    "openState": "Open",
                    "latitude": 30.26,
                    "longitude": -97.74,
                    "cid": "123",
                }
            ]
        }
    )
    place = json_of(run("maps_search", {"query": "coffee in austin"}))["results"][0]
    assert place["rating"] == 4.7 and place["reviews"] == 1290 and place["latitude"] == 30.26
    assert "cid" not in place


def test_shopping_search_does_not_send_a_page(api) -> None:
    route = api.get("/search/shopping").respond(json={"shopping": []})
    run("shopping_search", {"query": "trail shoes", "page": 3})
    assert "page" not in route.calls.last.request.url.params


def test_results_page(api) -> None:
    route = api.get("/search/serp").respond(
        json={
            "success": True,
            "organic": [
                {"position": 1, "title": "A", "url": "https://a.example", "domain": "a.example", "snippet": "s"}
            ],
            "ads": [{"title": "Ad"}],
            "peopleAlsoAsk": [{"question": "Why?"}],
            "relatedSearches": [{"query": "more"}],
            "videos": [],
            "knowledgeGraph": None,
            "aioverview": {"text": "Overview"},
        }
    )
    out = json_of(run("results_page", {"query": "best crm", "country": "DE", "language": "DE"}))
    assert dict(route.calls.last.request.url.params) == {"q": "best crm", "gl": "de", "hl": "de", "page": "1"}
    assert out["aiOverview"] == {"text": "Overview"}
    assert out["ads"] == [{"title": "Ad"}]
    # The results page names the address `url`; dropping it would leave results without links.
    assert out["organic"][0] == {
        "position": 1,
        "title": "A",
        "url": "https://a.example",
        "domain": "a.example",
        "snippet": "s",
    }


@pytest.mark.parametrize("off", [False, "false"])
def test_results_page_can_skip_the_ai_overview(api, off) -> None:
    route = api.get("/search/serp").respond(json={"success": True, "organic": []})
    run("results_page", {"query": "q", "include_ai_overview": off})
    assert route.calls.last.request.url.params["aioverview"] == "false"


def test_results_page_refuses_a_city_as_country(api) -> None:
    route = api.get("/search/serp").respond(json={})
    with pytest.raises(ValueError, match="two-letter"):
        run("results_page", {"query": "q", "country": "Berlin"})
    assert not route.called


def test_ai_answer(api) -> None:
    route = api.get("/search/ai").respond(
        json={
            "success": True,
            "answer": "plain",
            "answerMarkdown": "**Answer**",
            "citations": [{"url": "https://example.com"}],
            "sources": ["example.com"],
        }
    )
    messages = run("ai_answer", {"query": "best crm?", "engine": "gemini"})
    assert dict(route.calls.last.request.url.params) == {"q": "best crm?", "engine": "gemini"}
    assert messages[0].type == ToolInvokeMessage.MessageType.TEXT
    assert messages[0].message.text == "**Answer**"
    assert json_of(messages) == {
        "query": "best crm?",
        "engine": "gemini",
        "answer": "**Answer**",
        "citations": [{"url": "https://example.com"}],
        "sources": ["example.com"],
    }


def test_ai_answer_defaults_to_chatgpt_and_refuses_unknown_engines(api) -> None:
    route = api.get("/search/ai").respond(json={"answer": "x"})
    run("ai_answer", {"query": "q"})
    assert route.calls.last.request.url.params["engine"] == "chatgpt"
    with pytest.raises(ValueError, match="Unknown engine"):
        run("ai_answer", {"query": "q", "engine": "bard"})
    # Switched off on the API, so not offered.
    with pytest.raises(ValueError, match="Unknown engine"):
        run("ai_answer", {"query": "q", "engine": "perplexity"})


@pytest.mark.parametrize(
    ("status", "body", "message"),
    [
        (401, {"success": False, "message": "Unauthorized"}, "Invalid or missing Searlo API key"),
        (402, {"success": False, "message": "Insufficient credits"}, "Not enough Searlo credits"),
        (429, {"success": False, "message": "Too many requests"}, "429"),
        (503, {"success": False, "code": "UPSTREAM_UNAVAILABLE", "message": "Try again."}, "Try again"),
    ],
)
def test_api_errors_surface_with_a_clear_message(api, status, body, message) -> None:
    api.get("/search/web").respond(status, json=body)
    with pytest.raises(Exception, match=message):
        run("web_search", {"query": "q"})


def test_network_errors_surface(api) -> None:
    api.get("/search/news").mock(side_effect=httpx.ConnectError("boom"))
    with pytest.raises(Exception, match="Network error"):
        run("news_search", {"query": "q"})


def test_empty_query_is_refused_before_any_request(api) -> None:
    route = api.get("/search/web").respond(json={})
    with pytest.raises(ValueError):
        run("web_search", {"query": "  "})
    assert not route.called
