# Changelog

## 0.2.0 (2026-10-24)

First Marketplace submission.

- `manifest.yaml` declares the Marketplace tags `search`, `news` and `rag`.
- Results Page: organic results now keep their address. The API names it `url`; the tool kept only `link`, so every organic result came back without one.
- Results Page: new **Include AI overview** setting (on by default). A page whose overview has to be rendered costs more credits.
- Results Page: removed the device setting (the API returns the desktop layout for every device), and a country that is not a two-letter code is refused before any call.
- AI Answer engines: ChatGPT, Gemini, Microsoft Copilot.
- No credit prices in tool descriptions or the README; they link to https://searlo.tech/pricing.
- Source repository moved to https://github.com/eCodeVoyager/dify-plugin-searlo; MIT license added.

## 0.1.0 (2026-10-04)

Built, never published.
