# Plugin Submission

## Plugin information

- **Author**: searlo
- **Plugin name**: searlo
- **Version**: 0.1.0
- **Source repository**: https://github.com/eCodeVoyager/dify-plugin-searlo
- **Contact**: hello@searlo.tech

## Submission type

- [x] New plugin
- [ ] Version update

## What changed

New tool plugin for Searlo, a search API that returns live search results as clean JSON. Seven tools: Web Search, News Search, Image Search, Maps Search, Shopping Search, Results Page (the full results page with organic results, AI overview, ads, related questions and knowledge panel) and AI Answer (an AI answer engine's answer with the sources it cited). One credential: the user's Searlo API key, validated against the free credit-balance endpoint.

## Risk level

- [ ] Low risk
- [x] Medium risk
- [ ] High risk

The plugin only calls one fixed, documented HTTPS API (`https://api.searlo.tech/api/v1`). It is marked medium because it sends user content (the search query or question) to that external service.

## Required checks

- [x] I have read and followed the [Marketplace submission requirements](https://github.com/langgenius/dify-plugins/blob/main/docs/plugin-submission-requirements.md).
- [x] I have read and comply with the Plugin Developer Agreement.
- [ ] I tested this plugin on Dify Community Edition and Dify Cloud, or documented any limitation below.
- [x] The package contains only files needed at runtime.
- [x] The package does not contain secrets, local credentials, `.env` files, `.git` directories, virtual environments, caches, logs, or IDE files.
- [x] The package does not contain executables or bundled binaries, or I explained why they are required below.
- [x] The plugin README includes setup steps, usage instructions, required APIs or credentials, connection requirements, and the source repository link.
- [x] The plugin includes `PRIVACY.md` or a hosted privacy policy, and `manifest.yaml` references it.
- [x] All user-facing text is primarily in English, with any localized README files following the [i18n guidance](https://docs.dify.ai/en/develop-plugin/features-and-specs/plugin-types/multilingual-readme).

## Security and privacy notes

None of the listed sensitive capabilities. The plugin makes GET requests to one fixed host, `api.searlo.tech`, with a 15 to 150 second timeout per tool. It does not fetch user-supplied URLs, run code, or touch the filesystem. The API key is sent only in the `x-api-key` header to that host and never appears in errors or logs.

## Local validation

```
dify plugin package ./dify-plugin-searlo          # dify CLI 0.6.10: packaged successfully
python3 validator/validate-difypkg.py searlo-0.1.0.difypkg --pr-body-file PR_BODY.md
pytest                                           # 36 passed, HTTP mocked
```

## Reviewer notes

AI answers can take up to about 150 seconds, so `main.py` sets `MAX_REQUEST_TIMEOUT=180`.
