# Plugin Submission

## Plugin information

- **Author**: searlo
- **Plugin name**: searlo
- **Version**: 0.2.0
- **Source repository**: https://github.com/eCodeVoyager/dify-plugin-searlo
- **Contact**: hello@searlo.tech

## Submission type

- [x] New plugin
- [ ] Version update

## What changed

New tool plugin for Searlo, a live data API for AI apps: results pages, news, images, maps, shopping and AI answers as clean JSON.

**Why it is needed:** agents and workflows on Dify often need three kinds of fresh facts at once: a web result, a local business or product, and what an AI assistant itself says about a topic with the sources it cites. This plugin gives all of them behind one credential, with compact output made for a model's context.

Seven tools: Web Search, News Search, Image Search, Maps Search, Shopping Search, Results Page (the full results page with organic results, AI overview, ads, related questions and knowledge panel) and AI Answer (the answer of ChatGPT, Gemini or Microsoft Copilot, with the sources it cited). One credential: the user's Searlo API key, validated against the free credit-balance endpoint. Usage is billed in Searlo credits on the user's own account (new accounts get free credits).

## Risk level

- [ ] Low risk
- [x] Medium risk
- [ ] High risk

The plugin only calls one fixed, documented HTTPS API (`https://api.searlo.tech/api/v1`). It is marked medium because it sends user content (the search query or question) to that external service.

## Required checks

- [x] I have read and followed the [Marketplace submission requirements](https://github.com/langgenius/dify-plugins/blob/main/docs/plugin-submission-requirements.md).
- [x] I have read and comply with the [Plugin Development Guidelines](https://docs.dify.ai/en/develop-plugin/publishing/standards/contributor-covenant-code-of-conduct).
- [x] I tested this plugin on Dify Community Edition and Dify Cloud, or documented any limitation below.
- [x] The package contains only files needed at runtime.
- [x] The package does not contain secrets, local credentials, `.env` files, `.git` directories, virtual environments, caches, logs, or IDE files.
- [x] The package does not contain executables or bundled binaries, or I explained why they are required below.
- [x] The plugin README includes setup steps, usage instructions, required APIs or credentials, connection requirements, and the source repository link.
- [x] The plugin includes `PRIVACY.md` or a hosted privacy policy, and `manifest.yaml` references it.
- [x] All user-facing text is primarily in English, with any localized README files following the [i18n guidance](https://docs.dify.ai/en/develop-plugin/features-and-specs/plugin-types/multilingual-readme).

## Security and privacy notes

None of the listed sensitive capabilities. The validator's "arbitrary network requests" signal is the single `httpx.get` in `utils/searlo.py`: its URL is the fixed constant `https://api.searlo.tech/api/v1` plus a fixed path per tool, and user input only ever goes into query parameters. The plugin makes GET requests to that one host, `api.searlo.tech`, with a 15 to 150 second timeout per tool. It does not fetch user-supplied URLs, run code, or touch the filesystem. The API key is sent only in the `x-api-key` header to that host and never appears in errors or logs.

## Local validation

```
dify plugin package ./dify-plugin-searlo -o searlo-0.2.0.difypkg   # dify CLI 0.6.10, 18 December 2026: packaged successfully
                                                                   # 22 December 2026: manifest.yaml replaced (tags added), no other file changed
python3 validator/validate-difypkg.py searlo-0.2.0.difypkg --pr-body-file PR_BODY.md
                                                                   # dify-marketplace-toolkit: 0 blocking failures
python3 .github/scripts/governance/check_manifest_tags.py          # 0 errors
python3 .github/scripts/governance/check_packaging_rules.py        # 0 blocking findings, 0 warnings
pytest                                                             # 39 passed, HTTP mocked
```

Live check on 18 December 2026: each of the seven tools invoked through the SDK's own `Tool` class against `https://api.searlo.tech` (no mocks), all seven returned results.

## Reviewer notes

This replaces #4359, which was closed because `tags` was missing. `manifest.yaml` now declares `search`, `news` and `rag`. Nothing else in the package changed.

**Limitation, testing:** the tools were tested through the SDK (`dify_plugin`) against the live API as described above. They have not yet been run inside a Dify Community Edition or Dify Cloud workspace. We will fix anything your review finds there quickly; contact hello@searlo.tech or the source repository.

AI answers can take up to about 150 seconds, so `main.py` sets `MAX_REQUEST_TIMEOUT=180`.
