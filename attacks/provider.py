"""Pluggable cloud-LLM provider for the input-end experiments.

Default is a MOCK that recovers/returns nothing useful --- it exercises the
harness but is NOT a real measurement. To measure for real, set the provider
via the P3_LLM environment variable and fill in the API call below.

    export P3_LLM=openai      # then implement openai_provider with your key

NEVER commit API keys; read them from the environment.
"""
import os


def mock_provider(prompt):
    return "I cannot determine the specific numeric values or indicators."


def openai_provider(prompt):
    """OpenAI-compatible call. Works with OpenRouter (default), DeepSeek, or
    OpenAI by setting env vars; needs `pip install openai`.

        export P3_LLM=openai
        export P3_API_KEY=<your key>            # never hard-code / commit this
        export P3_MODEL=deepseek/deepseek-chat  # any OpenRouter model id
        # optional: export P3_BASE_URL=https://openrouter.ai/api/v1
    """
    from openai import OpenAI  # pip install openai
    client = OpenAI(
        base_url=os.environ.get("P3_BASE_URL", "https://openrouter.ai/api/v1"),
        api_key=os.environ["P3_API_KEY"],
    )
    r = client.chat.completions.create(
        model=os.environ.get("P3_MODEL", "deepseek/deepseek-chat"),
        messages=[{"role": "user", "content": prompt}],
        temperature=0,
    )
    return r.choices[0].message.content


def get_provider():
    name = os.environ.get("P3_LLM", "mock").lower()
    if name == "mock":
        return mock_provider
    if name == "openai":
        return openai_provider
    raise ValueError("unknown provider %r (set P3_LLM=mock|openai)" % name)


def is_mock():
    return os.environ.get("P3_LLM", "mock").lower() == "mock"
