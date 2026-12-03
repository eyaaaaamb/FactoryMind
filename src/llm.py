"""The only place that talks to the language model (Qwen, through Ollama)."""
import ollama

import config

# One client for the whole program (creating it is cheap, but once is enough).
_client = ollama.Client(host=config.OLLAMA_HOST)


def ask_llm(prompt: str) -> str:
    """Send one prompt to Qwen and return its text answer."""
    response = _client.chat(
        model=config.LLM_NAME,
        messages=[{"role": "user", "content": prompt}],
        think=False,       # skip Qwen's long hidden reasoning: much faster
        keep_alive="30m",  # keep the model in memory between questions
    )
    return response["message"]["content"]