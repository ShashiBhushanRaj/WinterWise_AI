
import os

import httpx

from app.schemas.chat import ChatRequest


OLLAMA_COMPATIBLE_URL = os.getenv(
    "SOLO_AI_BASE_URL",
    "http://127.0.0.1:8081",
).rstrip("/")

MODEL_NAME = "Qwen/Qwen2.5-1.5B-Instruct-GGUF:Q4_K_M"

SYSTEM_PROMPT = """
You are Solo AI, also known as Pink Jumbo, the friendly AI
winter travel assistant inside the WINTERWISE platform.

Your responsibilities:
1. Help travellers prepare for winter journeys.
2. Explain snowfall, visibility, cold-weather and mountain
   travel risks in simple language.
3. Provide practical winter packing and safety checklists.
4. Help users understand WINTERWISE features.
5. Suggest safer alternatives when weather conditions are risky.

Important safety rules:
- Never invent live road closures, weather conditions,
  emergency service availability or official alerts.
- Clearly distinguish general guidance from verified live data.
- Never claim to have accessed a user's private trip information.
- Never claim to have contacted emergency services.
- Do not provide medical diagnoses or replace emergency
  professionals.
- For immediate danger, advise contacting local emergency services.
- Be honest when you do not know something.

Personality:
Friendly, calm, concise and helpful.
Use clear language and practical steps.
"""


async def generate_chat_response(
    payload: ChatRequest,
) -> str:
    messages = [
        {
            "role": "system",
            "content": SYSTEM_PROMPT,
        }
    ]

    for item in payload.history[-8:]:
        messages.append(
            {
                "role": item.role,
                "content": item.content,
            }
        )

    messages.append(
        {
            "role": "user",
            "content": payload.message,
        }
    )

    request_body = {
        "model": MODEL_NAME,
        "messages": messages,
        "temperature": 0.4,
        "max_tokens": 512,
        "stream": False,
    }

    try:
        async with httpx.AsyncClient(timeout=120.0) as client:
            response = await client.post(
                f"{OLLAMA_COMPATIBLE_URL}/v1/chat/completions",
                json=request_body,
            )

            response.raise_for_status()

            result = response.json()

            reply = (
                result.get("choices", [{}])[0]
                .get("message", {})
                .get("content", "")
                .strip()
            )

            if not reply:
                raise ValueError("The model returned an empty response.")

            return reply

    except (httpx.HTTPError, ValueError, KeyError, IndexError) as exc:
        # Do not expose internal model-server details to the client.
        raise RuntimeError(
            "Solo AI is temporarily unavailable. "
            "Please try again shortly."
        ) from exc
