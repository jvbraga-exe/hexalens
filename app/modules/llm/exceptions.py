class LLMProviderUnavailableError(Exception):
    pass

class LLMProviderTimeoutError(Exception):
    pass

class LLMRateLimitError(Exception):
    pass

class MCPServerUnavailableError(Exception):
    pass
