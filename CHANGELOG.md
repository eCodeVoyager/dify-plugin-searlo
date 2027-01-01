# Changelog

## 0.2.2 (2027-01-01)

- Web Search: results carry `domain`, before the link, and `resolved` when the link is a redirect; the answer says from when such links open (`gotoResolveAfter`). A fresh link can be a redirect that opens about three minutes after the search; until now a model saw only that address. The tool description tells it to cite the domain.
- Results Page: organic results carry `resolved` too, and `domain` stands before `url`.
- No change to any parameter.

## 0.2.1 (2026-12-31)

- Marketplace tags: `rag` is removed from `manifest.yaml` and `provider/searlo.yaml`; `search` and `news` stay. Measured on 31 December 2026: the Marketplace search lists plugins tagged `rag` only to Dify 1.9.0 and later, so older installations could not find the plugin.
- README: the answer-time figures of September 2026 are removed.
- No change to any tool.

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
