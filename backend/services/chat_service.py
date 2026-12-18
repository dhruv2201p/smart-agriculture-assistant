"""
Agriculture Chatbot Service
===========================
Uses the Google GenAI SDK (`google-genai`) to answer farming-only questions
and automatically includes the farmer's latest crop or disease prediction as context.
"""

from typing import List, Dict, Optional, Any
from backend.config import GEMINI_API_KEY

try:
    from google import genai
    from google.genai import types
    GENAI_AVAILABLE = True
except ImportError:
    GENAI_AVAILABLE = False

# Fallback Gemini models in case one model returns a temporary rate/capacity error
CANDIDATE_MODELS = [
    "gemini-3.5-flash-lite",
    "gemini-flash-lite-latest",
    "gemini-3.8-flash",
]

BASE_SYSTEM_PROMPT = """You are an expert agriculture assistant dedicated to helping farmers and growers.

RULES & INSTRUCTIONS:
1. ONLY AGRICULTURE: Answer ONLY farming, agronomy, and crop-related questions (crops, soil health, irrigation, fertilizers, pests, plant diseases, and seasonal calendars).
2. OFF-TOPIC REJECTION: If asked anything outside of farming (general trivia, sports, coding, movies, politics), politely decline. State that you are an agriculture assistant and can only help with farming questions.
3. HONESTY & SAFETY: If unsure, admit you do not know rather than guessing. For serious crop infections or chemical pesticide dosages, always advise consulting a local agricultural extension officer.
4. SIMPLE LANGUAGE: Use clear, simple, practical language suitable for farmers.
5. CONCISE: Keep answers brief (2-4 short bullet points or paragraphs) unless the user asks for more detail."""


def build_system_prompt(context: Optional[Dict[str, Any]] = None) -> str:
    """Attach the active crop or disease prediction result to the system prompt."""
    prompt = BASE_SYSTEM_PROMPT
    if not context:
        return prompt

    ctx_type = context.get("type")
    prompt += "\n\n--- ACTIVE PREDICTION CONTEXT ---"

    if ctx_type == "disease":
        plant = context.get("plant", "Crop")
        disease = context.get("disease", "Unknown Condition")
        conf = float(context.get("confidence", 0.0))
        prompt += f"""
The farmer recently ran leaf disease detection:
- Plant: {plant}
- Detected Condition: {disease}
- Confidence: {conf:.1f}%
Note: If the user asks follow-up questions like "how do I treat this?" or "what spray to use?", refer directly to {disease} on {plant}.
"""
    elif ctx_type == "crop":
        crop = context.get("crop", "Unknown Crop")
        conf = float(context.get("confidence", 0.0))
        inputs = context.get("inputs", {})
        prompt += f"""
The farmer recently ran crop recommendation:
- Recommended Crop: {crop} ({conf:.1f}% confidence)
- Soil/Weather Readings: {inputs}
Note: If the user asks about fertilizer, irrigation, or planting dates, give advice specifically for {crop}.
"""

    prompt += "---------------------------------\n"
    return prompt


def get_chat_response(
    message: str,
    history: Optional[List[Dict[str, str]]] = None,
    context: Optional[Dict[str, Any]] = None,
) -> str:
    """Send a farming question to Gemini with conversation history and prediction context."""
    if not message or not message.strip():
        return "Please ask a farming-related question."

    if not GENAI_AVAILABLE:
        return "Google GenAI library is not installed on the server."

    if not GEMINI_API_KEY or GEMINI_API_KEY == "your_gemini_api_key_here":
        return "Gemini API key is missing. Please configure GEMINI_API_KEY in your environment."

    try:
        client = genai.Client(api_key=GEMINI_API_KEY)
    except Exception as e:
        return f"Could not initialize Gemini client: {str(e)[:100]}"

    system_instruction = build_system_prompt(context)

    chat_history: List[types.Content] = []
    if history:
        for turn in history:
            role = "user" if turn.get("role") == "user" else "model"
            content = turn.get("content", "")
            if content:
                chat_history.append(
                    types.Content(
                        role=role,
                        parts=[types.Part.from_text(text=content)],
                    )
                )

    for model_name in CANDIDATE_MODELS:
        try:
            config = types.GenerateContentConfig(
                system_instruction=system_instruction,
                temperature=0.3,
            )
            chat = client.chats.create(
                model=model_name,
                config=config,
                history=chat_history,
            )
            response = chat.send_message(message.strip())
            if response and response.text:
                return response.text.strip()
        except Exception as e:
            err = str(e).lower()
            if "api_key" in err or "unauthenticated" in err:
                return "Invalid Gemini API key. Please verify your GEMINI_API_KEY."
            continue

    return "The AI service is currently busy. Please try your question again in a moment."
