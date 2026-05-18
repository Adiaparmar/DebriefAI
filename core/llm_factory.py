import os
import time
import functools
from langchain_mistralai import ChatMistralAI

_RETRYABLE_CODES = {429, 500, 502, 503, 504}
_MAX_RETRIES = 4
_BASE_DELAY  = 2.0  


def get_llm(temperature: float = 0.3) -> ChatMistralAI:
    return ChatMistralAI(
        model="mistral-small-latest",
        mistral_api_key=os.getenv("MISTRAL_API_KEY"),
        temperature=temperature,
        max_retries=3,      
        timeout=60,
    )


def with_retry(func):
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        delay = _BASE_DELAY
        for attempt in range(1, _MAX_RETRIES + 1):
            try:
                return func(*args, **kwargs)
            except Exception as e:
                err_str = str(e)
                is_retryable = any(str(code) in err_str for code in _RETRYABLE_CODES)
                if is_retryable and attempt < _MAX_RETRIES:
                    print(f"[LLM] Transient error (attempt {attempt}/{_MAX_RETRIES}), "
                          f"retrying in {delay:.0f}s… ({e})")
                    time.sleep(delay)
                    delay *= 2   # exponential backoff
                else:
                    raise        # re-raise on non-retryable or final attempt
    return wrapper
