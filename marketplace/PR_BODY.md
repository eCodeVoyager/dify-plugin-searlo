# Plugin Submission

## Plugin information

- **Author**: searlo
- **Plugin name**: searlo
- **Version**: 0.2.2
- **Source repository**: https://github.com/eCodeVoyager/dify-plugin-searlo
- **Contact**: hello@searlo.tech

## Submission type

- [ ] New plugin
- [x] Version update

## What changed

Version update of the Searlo tool plugin; 0.2.0 was merged in #4434. This request first carried 0.2.1. 0.2.2 includes it and takes its place.

- **Web Search:** every result names its site: `domain` stands before `link`. When the link is a redirect, the result also carries `resolved: false`, and the answer carries `gotoResolveAfter`, the time from which such links open (about three minutes after the search). Until now a model saw only the redirect address. The tool description says to cite the domain of such a result.
- **Results Page:** organic results carry `resolved` too, and `domain` stands before `url`.
- **Marketplace tags:** `rag` is removed from `manifest.yaml` and `provider/searlo.yaml`; `search` and `news` stay. Measured on 31 December 2026 with the Marketplace search API: the query `searlo` returns the plugin when the request carries `X-Dify-Version` 1.9.0 or later, and nothing with no version or with 1.8.1. A filter on the tag `rag` returns 71 plugins with version 1.9.0 and none without a version. So installations before 1.9.0 could not find the plugin.
- **README:** the answer-time figures measured in September 2026 are removed, and the Web Search row names the new fields.
- **Version:** `manifest.yaml` and `pyproject.toml` say 0.2.2.

Seven files differ from the published 0.2.0 package: `manifest.yaml`, `provider/searlo.yaml`, `README.md`, `pyproject.toml`, `tools/web_search.py`, `tools/web_search.yaml` and `tools/results_page.py`. No breaking changes: tool names and parameters are the same, and no output field was removed or renamed.

This PR also removes `searlo-0.2.0.difypkg` from the directory, as the curation policy asks (one version per directory, and all versions of a plugin declare the same tags). 0.2.0 stays available as a GitHub Release of the source repository.

## Risk level

- [ ] Low risk
- [x] Medium risk
- [ ] High risk

Unchanged from 0.2.0. The plugin only calls one fixed, documented HTTPS API (`https://api.searlo.tech/api/v1`). It is marked medium because it sends user content (the search query or question) to that external service.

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

Unchanged from 0.2.0. None of the listed sensitive capabilities. The validator's "arbitrary network requests" signal is the single `httpx.get` in `utils/searlo.py`: its URL is the fixed constant `https://api.searlo.tech/api/v1` plus a fixed path per tool, and user input only ever goes into query parameters. The plugin makes GET requests to that one host, `api.searlo.tech`, and every tool sets a request timeout. It does not fetch user-supplied URLs, run code, or touch the filesystem. The API key is sent only in the `x-api-key` header to that host and never appears in errors or logs.

## Local validation

```
git archive v0.2.2 | tar -x -C export/dify-plugin-searlo           # clean export of the tagged commit
dify plugin package ./dify-plugin-searlo -o searlo-0.2.2.difypkg   # dify CLI 0.6.10, 1 January 2027: packaged successfully
python3 validator/validate-difypkg.py searlo-0.2.2.difypkg --pr-body-file PR_BODY.md
                                                                   # dify-marketplace-toolkit 83ee707: 0 blocking failures
python3 validator/check-pr-body.py --pr-body-file PR_BODY.md       # passed
python3 validator/check-pkg-paths.py                               # one added package, one older version removed
python3 .github/scripts/governance/check_packaging_rules.py        # 0 blocking findings, 0 warnings
python3 .github/scripts/governance/check_manifest_tags.py          # 0 errors
pytest                                                             # 40 passed, HTTP mocked
ruff check . && ruff format --check .                              # clean
```

## Reviewer notes

**Limitation, testing:** the new output fields are covered by automated tests with HTTP mocked. The tools were not called against the live API for this version, and we have not run the plugin inside a Dify Community Edition or Dify Cloud workspace. We will fix anything your review finds quickly; contact hello@searlo.tech or the source repository.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
