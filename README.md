# Searlo

Live search results as clean JSON for Dify apps, agents and workflows: web, news, images, maps, shopping, the full results page, and AI answers with their cited sources.

**Author:** searlo · **Type:** tool · **Source:** https://github.com/eCodeVoyager/dify-plugin-searlo · **Contact:** hello@searlo.tech

## Features

| Tool | What it returns |
|---|---|
| Web Search | Organic results: position, title, link, snippet, date |
| News Search | Articles: headline, link, snippet, publisher, date |
| Image Search | Images: image URL, thumbnail, width, height, source page |
| Maps Search | Places: name, address, rating, review count, category, phone, website, opening state, coordinates |
| Shopping Search | Products: title, price, discount, merchant, shipping, rating, link |
| Results Page | The full results page: organic results (with `url`), AI overview, ads, related questions, related searches, videos, knowledge panel |
| AI Answer | An AI engine's answer with the sources it cited: ChatGPT, Gemini, Microsoft Copilot, Google AI Mode or Grok |

Each call uses Searlo credits from your account; the credits per tool are on [searlo.tech/pricing](https://searlo.tech/pricing). A call that fails uses none. Web search answers in about 1 second at the median (p90 about 2.5 seconds, measured September 2026). AI answers often take 20 to 70 seconds.

## Setup

1. Create an account at [dashboard.searlo.tech](https://dashboard.searlo.tech/auth). New accounts get free credits; no card is needed.
2. Copy your API key (it starts with `sk_`) from the Searlo dashboard.
3. In Dify, open **Tools → Searlo → Authorize**, paste the key and save. Dify checks the key by reading your credit balance, which is free.

## Connection requirements

The plugin connects to one host over HTTPS: `api.searlo.tech` (port 443). A self-hosted Dify needs outbound network access to that host. No other endpoint or base URL is used.

## Usage

- **Agents:** add any of the seven tools to an agent. The model fills in the query; you set the number of results, country, language and engine in the tool settings.
- **Workflows:** add a Searlo tool node. Search tools return `{"query": ..., "results": [...]}` as JSON. The Results Page tool returns each section of the page. AI Answer returns the answer as text, plus JSON with `answer`, `citations` and `sources` (the cited domains).
- **Location:** country is a two-letter code (`us`, `de`). City and state are not available as a setting; for Maps Search, put the city in the query.
- **Results Page:** the AI overview is included by default. A page whose overview has to be rendered costs more credits; switch **Include AI overview** off to skip it.

Example: Maps Search with the query `coffee shops in Austin TX` returns:

```json
{"query": "coffee shops in Austin TX", "results": [{"position": 1, "title": "...", "address": "...", "rating": 4.7, "reviews": 1290, "phone": "...", "website": "..."}]}
```

API reference: [searlo.tech/docs](https://searlo.tech/docs).

## Privacy

The plugin sends your queries and your API key to the Searlo API (`api.searlo.tech`) and nothing else. See [PRIVACY.md](PRIVACY.md).

Searlo is independent and not affiliated with Google, OpenAI, Microsoft or xAI.
