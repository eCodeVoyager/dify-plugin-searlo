from typing import Any

from dify_plugin import ToolProvider
from dify_plugin.errors.tool import ToolProviderCredentialValidationError

from utils.searlo import SearloAPIError, searlo_get


class SearloProvider(ToolProvider):
    def _validate_credentials(self, credentials: dict[str, Any]) -> None:
        # Reading the credit balance is free and needs a valid key.
        try:
            searlo_get(credentials.get("api_key", ""), "/credit/balance", {}, timeout=15)
        except SearloAPIError as exc:
            raise ToolProviderCredentialValidationError(str(exc)) from exc
