import json
import logging
import re
from typing import Optional, Type, TypeVar
from pydantic import BaseModel
from config import settings

logger = logging.getLogger(__name__)
T = TypeVar("T", bound=BaseModel)


def _extract_json_text(raw: str) -> str:
    text = raw.strip()
    fence_match = re.search(r"```(?:json)?\s*([\s\S]*?)```", text)
    if fence_match:
        return fence_match.group(1).strip()
    return text


async def generate_structured_json(
    system_prompt: str,
    user_prompt: str,
    response_model: Type[T],
    temperature: float = 0.3,
) -> Optional[T]:
    """
    Invoke the configured LLM (Gemini or OpenAI) and validate output into a Pydantic model.
    Returns None if no API key is configured or if the LLM call fails, allowing agents
    to fall back to deterministic planning with explicit 'estimated' data labels.
    """
    provider = settings.active_llm_provider
    if provider == "none":
        return None

    schema_json = json.dumps(response_model.model_json_schema(), indent=2)
    full_system = (
        f"{system_prompt}\n\n"
        f"You MUST respond ONLY with valid JSON matching this JSON Schema:\n{schema_json}\n"
        "Do not include markdown commentary outside the JSON."
    )

    try:
        if provider == "gemini":
            from langchain_google_genai import ChatGoogleGenerativeAI
            from langchain_core.messages import SystemMessage, HumanMessage

            llm = ChatGoogleGenerativeAI(
                model=settings.GEMINI_MODEL,
                google_api_key=settings.GEMINI_API_KEY,
                temperature=temperature,
            )
            result = await llm.ainvoke(
                [SystemMessage(content=full_system), HumanMessage(content=user_prompt)]
            )
            raw_text = result.content if isinstance(result.content, str) else str(result.content)
        elif provider == "openai":
            from langchain_openai import ChatOpenAI
            from langchain_core.messages import SystemMessage, HumanMessage

            llm = ChatOpenAI(
                model=settings.OPENAI_MODEL,
                api_key=settings.OPENAI_API_KEY,
                temperature=temperature,
            )
            result = await llm.ainvoke(
                [SystemMessage(content=full_system), HumanMessage(content=user_prompt)]
            )
            raw_text = result.content if isinstance(result.content, str) else str(result.content)
        else:
            return None

        cleaned = _extract_json_text(raw_text)
        data = json.loads(cleaned)
        return response_model.model_validate(data)
    except Exception as exc:
        logger.warning("LLM structured generation failed (%s): %s", provider, exc)
        return None
