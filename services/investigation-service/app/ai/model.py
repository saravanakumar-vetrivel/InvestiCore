from langchain_google_genai import ChatGoogleGenerativeAI
from app.core.config import Settings


def build_gemini_llm(settings: Settings) -> ChatGoogleGenerativeAI:
    if not settings.GOOGLE_API_KEY:
        raise RuntimeError("GOOGLE_API_KEY is not configured")
    return ChatGoogleGenerativeAI(
        model=settings.GEMINI_MODEL,
        api_key=settings.GOOGLE_API_KEY,
        temperature=0,
        timeout=35,
        max_retries=1,
    )
