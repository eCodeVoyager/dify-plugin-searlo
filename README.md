# Searlo

Live search results as clean JSON for Dify apps, agents and workflows: web, news, images, maps, shopping, the full results page, and AI answers with their cited sources.

**Author:** searlo · **Type:** tool · **Source:** https://github.com/eCodeVoyager/dify-plugin-searlo · **Contact:** hello@searlo.tech

## Features

| Tool | What it returns | Credits |
|---|---|---|
| Web Search | Organic results: position, title, link, snippet, date | 1 |
| News Search | Articles: headline, link, snippet, publisher, date | 1 |
| Image Search | Images: image URL, thumbnail, width, height, source page | 1 |
| Maps Search | Places: name, address, rating, review count, category, phone, website, opening state, coordinates | 1 |
| Shopping Search | Products: title, price, discount, merchant, shipping, rating, link | 1 |
| Results Page | The full results page: organic results, AI overview, ads, related questions, related searches, videos, knowledge panel | 3 per page |
| AI Answer | An AI engine's answer with the sources it cited: ChatGPT (8 credits), Copilot (8), AI Mode (5), Grok (6), Gemini (4), Perplexity (2) | 2 to 8 |

Credits cost from $0.80 per 1,000 (5,000 credits for $3.99) down to $0.20 per 1,000 on the largest pack; see [searlo.tech/pricing](https://searlo.tech/pricing). Web search answers in about 1 second at the median (p90 about 2.5 seconds, measured September 2026). AI answers often take 20 to 70 seconds.

## Setup

1. Create an account at [searlo.tech](https://searlo.tech). New accounts get 3,000 free credits; no card is needed.
2. Copy your API key (it starts with `sk_`) from the Searlo dashboard.
3. In Dify, open **Tools → Searlo → Authorize**, paste the key and save. Dify checks the key by reading your credit balance, which is free.


## Connection requirements

The plugin connects to one host over HTTPS: `api.searlo.tech` (port 443). A self-hosted Dify needs outbound network access to that host. No other endpoint or base URL is used.

## Usage

- **Agents:** add any of the seven tools to an agent. The model fills in the query; you set the number of results, country, language and engine in the tool settings.
- **Workflows:** add a Searlo tool node. Search tools return `{"query": ..., "results": [...]}` as JSON. The Results Page tool returns each section of the page. AI Answer returns the answer as text, plus JSON with `answer`, `citations` and `sources`.

Example: Maps Search with the query `coffee shops in Austin TX` returns:

```json
{"query": "coffee shops in Austin TX", "results": [{"position": 1, "title": "...", "address": "...", "rating": 4.7, "reviews": 1290, "phone": "...", "website": "..."}]}
```

## Privacy

The plugin sends your queries and your API key to the Searlo API (`api.searlo.tech`) and nothing else. See [PRIVACY.md](PRIVACY.md).
