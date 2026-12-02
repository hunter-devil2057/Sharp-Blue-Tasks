import os
from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI

load_dotenv()

API_KEY = os.getenv("GEMINI_API_KEY")
if not API_KEY:
    raise ValueError("Warning!!! Google Gemini's API Key is Missing")

# Preference order. Override in .env, e.g.
# GEMINI_MODELS=gemini-3.6-flash,gemini-2.5-flash,gemini-2.5-flash-lite
DEFAULT_MODELS = (
    "gemini-3.6-flash,gemini-3.5-flash,gemini-2.5-flash,"
    "gemini-2.5-flash-lite,gemini-3.8-flash,gemini-3.7-flash"
)
MODEL_CHAIN = [m.strip() for m in os.getenv("GEMINI_MODELS", DEFAULT_MODELS).split(",") if m.strip()]


def _build(model_name):
    return ChatGoogleGenerativeAI(
        model=model_name, 
        google_api_key=API_KEY, 
        max_output_tokens=8192, 
        timeout=60, 
        max_retries=0)


def get_llm():
    models = [_build(name) for name in MODEL_CHAIN]
    chain = models[0].with_fallbacks(models[1:])   # try each model once, in order
    # If ALL models are busy, wait a moment and run the whole round again
    chain = chain.with_retry(
        stop_after_attempt=3,
        wait_exponential_jitter=True,
        exponential_jitter_params={"initial": 3, "max": 20},
    )
    print(f"LLM chain: {' -> '.join(MODEL_CHAIN)}", flush=True)
    return chain