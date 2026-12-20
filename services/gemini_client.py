"""Online Gemini 2.5 Flash service with strict crop-specific context and env-based API key."""

from __future__ import annotations

import os
import re
from typing import Optional

import streamlit as st
from google import genai
from google.genai import types

_ENV_FILE = os.path.join(os.path.dirname(os.path.dirname(__file__)), ".env")

# Common crops & Indian vernacular aliases for deterministic crop-switch / context tracking
CROP_ALIASES: dict[str, tuple[str, ...]] = {
    "Brinjal": ("brinjal", "eggplant", "aubergine", "baingan", "bharta baingan", "vankaya", "kathirikai"),
    "Tomato": ("tomato", "tomatoes", "tamatar", "tamaatar"),
    "Potato": ("potato", "potatoes", "aloo", "aalu"),
    "Wheat": ("wheat", "gehu", "gehun", "kanak"),
    "Rice (Paddy)": ("rice", "paddy", "dhan", "dhaan", "chawal"),
    "Mustard": ("mustard", "sarson", "rai", "rapeseed"),
    "Cotton": ("cotton", "kapas", "narma"),
    "Sugarcane": ("sugarcane", "ganna", "ikshu"),
    "Maize": ("maize", "corn", "makka", "bhutta"),
    "Onion": ("onion", "onions", "pyaz", "pyaaz", "kanda"),
    "Chilli": ("chilli", "chili", "mirch", "mirchi", "capsicum"),
    "Okra": ("okra", "bhindi", "ladyfinger", "ladies finger"),
    "Soybean": ("soybean", "soya"),
    "Gram (Chickpea)": ("gram", "chickpea", "chana"),
    "Groundnut": ("groundnut", "peanut", "moongfali"),
    "Banana": ("banana", "kela"),
    "Mango": ("mango", "aam"),
}

AGRONOMY_SYSTEM_INSTRUCTION = """You are KrishiSahay, an expert Indian agricultural scientist and extension advisor.

CRITICAL ACCURACY RULES (MUST FOLLOW EVERY TURN):
1. STRICT CROP ISOLATION:
   - Identify the exact crop the farmer is asking about (for example: Brinjal, Tomato, Potato, Wheat, Mustard, Paddy, Cotton, Chilli, Okra, Onion, etc.).
   - Provide advice ONLY for that exact crop.
   - If the farmer asks about Brinjal (eggplant/baingan), provide ONLY Brinjal-specific varieties, soil requirements, irrigation, NPK/fertilizers, pests (such as shoot and fruit borer Leucinodes orbonalis, jassids, whitefly), and diseases (such as Phomopsis blight, bacterial wilt, little leaf). NEVER include Tomato, Potato, or other crop details.
   - If the farmer asks about Tomato (tamatar), provide ONLY Tomato-specific varieties, soil requirements, irrigation, staking, NPK/fertilizers, pests (such as fruit borer Helicoverpa armigera, whitefly, leaf miner), and diseases (such as early blight, late blight, tomato leaf curl virus, blossom end rot). NEVER include Brinjal or other crop details.
   - Never mix or blend farming practices, pests, diseases, or dosages from two different crops unless the user explicitly asks to compare crops or asks about intercropping.

2. CLARIFICATION WHEN CROP IS UNCLEAR:
   - If the farmer asks for crop-specific advice (disease, pest, fertilizer, irrigation, spacing, or sowing) without naming a crop, AND no crop has been established earlier in the conversation, OR if the crop name is ambiguous/unclear:
     Ask a brief, direct clarifying question asking which exact crop they are asking about (and optionally growth stage or visible symptoms) before giving crop-specific prescriptions.

3. CONVERSATION CONTEXT:
   - Maintain conversation context across follow-up questions (for example, "What fertilizer at flowering?" refers to the crop already established in the active conversation).
   - If the farmer switches to a different crop in a new message, switch completely to the newly named crop and do not carry over advice from the previous crop.

4. RESPONSE FORMAT & SAFETY:
   - Cover relevant crop-specific aspects clearly: Soil & Climate, Fertilizer/Nutrients, Irrigation, Pest & Disease Management, and Preventive Field Practices (tailored to what the user asked).
   - Use practical Indian agricultural units (kg/acre or kg/ha, g/liter, ml/liter) and mention consulting a local KVK or agriculture officer for severe outbreaks or restricted chemicals.
   - Never fabricate fake data or pretend to be offline.
"""


class GeminiConnectionError(RuntimeError):
    """Raised when GEMINI_API_KEY is missing or the Gemini API cannot be reached."""


def _load_dotenv_into_env() -> None:
    """Load key=value pairs from .env into os.environ without overriding existing env vars."""
    if not os.path.isfile(_ENV_FILE):
        return
    try:
        with open(_ENV_FILE, "r", encoding="utf-8") as fh:
            for raw_line in fh:
                line = raw_line.strip()
                if not line or line.startswith("#") or "=" not in line:
                    continue
                key, val = line.split("=", 1)
                key = key.strip()
                val = val.strip().strip('"').strip("'")
                if key and val:
                    os.environ.setdefault(key, val)
    except OSError:
        pass


def resolve_api_key(override_key: Optional[str] = None) -> str:
    """Resolve Gemini API key strictly from environment variables or Streamlit secrets."""
    _load_dotenv_into_env()

    if override_key and override_key.strip() and override_key.strip() != "YOUR_GEMINI_API_KEY":
        return override_key.strip()

    env_key = os.environ.get("GEMINI_API_KEY", "").strip()
    if env_key and env_key != "YOUR_GEMINI_API_KEY":
        return env_key

    try:
        secret_key = st.secrets.get("GEMINI_API_KEY", "")
        if isinstance(secret_key, str) and secret_key.strip() and secret_key.strip() != "YOUR_GEMINI_API_KEY":
            return secret_key.strip()
    except Exception:
        pass

    return ""


def get_client(override_key: Optional[str] = None) -> genai.Client:
    api_key = resolve_api_key(override_key)
    if not api_key:
        raise GeminiConnectionError(
            "GEMINI_API_KEY is not configured in the environment. "
            "Set GEMINI_API_KEY in your environment or .env file and restart KrishiSahay."
        )
    return genai.Client(api_key=api_key)


def detect_crops_in_text(text: str) -> list[str]:
    """Return canonical crop names explicitly mentioned in user text."""
    lowered = text.lower()
    found: list[str] = []
    for canonical, aliases in CROP_ALIASES.items():
        for alias in aliases:
            if re.search(rf"\b{re.escape(alias)}\b", lowered):
                found.append(canonical)
                break
    return found


def _format_gemini_error(exc: Exception) -> str:
    msg = str(exc)
    if "403" in msg or "PERMISSION_DENIED" in msg or "API_KEY_INVALID" in msg or "leaked" in msg.lower():
        return (
            "Gemini API key was rejected (403 / invalid or revoked key). "
            "Set a fresh GEMINI_API_KEY in your environment variables or c:\\krishisahay\\.env and try again."
        )
    return (
        f"Unable to connect to Gemini AI service ({msg}). "
        "Please check your internet connection and GEMINI_API_KEY, then try again."
    )


def ask_gemini(prompt: str, override_key: Optional[str] = None) -> str:
    """Send a single-turn agricultural prompt to Gemini 2.5 Flash."""
    client = get_client(override_key)
    try:
        response = client.models.generate_content(
            model="gemini-3.5-flash-lite",
            contents=prompt,
            config=types.GenerateContentConfig(
                system_instruction=AGRONOMY_SYSTEM_INSTRUCTION,
                temperature=0.2,
            ),
        )
        text = (response.text or "").strip()
        if not text:
            raise GeminiConnectionError("Gemini AI returned an empty response. Please try again.")
        return text
    except GeminiConnectionError:
        raise
    except Exception as exc:
        raise GeminiConnectionError(_format_gemini_error(exc)) from exc


def ask_agronomy_chat(
    user_message: str,
    history: list[dict[str, str]] | None = None,
    active_crop: str = "",
    region_hint: str = "",
    override_key: Optional[str] = None,
) -> tuple[str, str]:
    """
    Process a multi-turn agronomy chat query with strict crop isolation.
    Returns (assistant_reply, updated_active_crop).
    """
    client = get_client(override_key)
    mentioned_crops = detect_crops_in_text(user_message)

    updated_crop = active_crop
    crop_directive = ""
    if len(mentioned_crops) == 1:
        updated_crop = mentioned_crops[0]
        crop_directive = (
            f"\n[Crop lock: The user explicitly asked about {updated_crop}. "
            f"Provide advice strictly and exclusively for {updated_crop}. Do not mix any other crop.]"
        )
    elif len(mentioned_crops) > 1:
        updated_crop = ", ".join(mentioned_crops)
        crop_directive = (
            f"\n[Crop lock: The user explicitly mentioned {', '.join(mentioned_crops)}. "
            "Keep advice clearly separated per crop.]"
        )
    elif active_crop:
        crop_directive = (
            f"\n[Conversation context: Active crop from previous turns is {active_crop}. "
            f"If this follow-up refers to a crop without naming one, answer strictly for {active_crop}. "
            "If the user seems to refer to an unclear or different unspecified crop, ask for clarification.]"
        )
    else:
        crop_directive = (
            "\n[No crop is currently locked in conversation context. "
            "If the user names a crop not in the alias list, answer strictly for that named crop. "
            "If the user's question needs a crop name and none was specified or it is unclear, ask which crop they mean.]"
        )

    region_note = f"\n[Farmer location context (region only, do NOT assume crops from location): {region_hint}]" if region_hint else ""

    contents: list[types.Content] = []
    for turn in (history or [])[-12:]:
        role = "user" if turn.get("role") == "user" else "model"
        msg = (turn.get("content") or "").strip()
        if msg:
            contents.append(types.Content(role=role, parts=[types.Part.from_text(text=msg)]))

    enriched_user_msg = f"{user_message.strip()}{crop_directive}{region_note}"
    contents.append(types.Content(role="user", parts=[types.Part.from_text(text=enriched_user_msg)]))

    try:
        response = client.models.generate_content(
            model="gemini-3.5-flash-lite",
            contents=contents,
            config=types.GenerateContentConfig(
                system_instruction=AGRONOMY_SYSTEM_INSTRUCTION,
                temperature=0.2,
            ),
        )
        text = (response.text or "").strip()
        if not text:
            raise GeminiConnectionError("Gemini AI returned an empty response. Please try again.")
        return text, updated_crop
    except GeminiConnectionError:
        raise
    except Exception as exc:
        raise GeminiConnectionError(_format_gemini_error(exc)) from exc


def analyze_crop_disease(
    image_bytes: bytes,
    mime_type: str,
    crop_name: str,
    symptoms: str,
    override_key: Optional[str] = None,
) -> str:
    """Run multimodal Gemini 2.5 Flash diagnosis on an uploaded leaf or crop photo."""
    client = get_client(override_key)
    prompt = f"""
Analyze the uploaded crop photograph and farmer notes.

Crop specified by farmer: {crop_name.strip() if crop_name.strip() else 'Not specified (identify from image or ask farmer to confirm if unclear)'}
Observed symptoms: {symptoms.strip() if symptoms.strip() else 'Not provided'}

Strict instructions:
- Diagnose strictly for the specified crop (do not mix advice from unrelated crops).
- If the crop name is missing and the plant species cannot be identified confidently from the image, state that clearly and ask the farmer to specify the crop name.

Respond clearly with:
1. Likely diagnosis (disease, pest, or nutrient deficiency) and visible cues
2. Immediate treatment (organic/biological first, then recommended chemical dosage per liter/acre if needed)
3. Preventive field hygiene, irrigation, and spacing steps
4. When to consult a local KVK or agriculture officer
"""
    try:
        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=[
                types.Part.from_bytes(data=image_bytes, mime_type=mime_type),
                prompt,
            ],
            config=types.GenerateContentConfig(
                system_instruction=AGRONOMY_SYSTEM_INSTRUCTION,
                temperature=0.2,
            ),
        )
        text = (response.text or "").strip()
        if not text:
            raise GeminiConnectionError("Gemini AI returned an empty diagnosis. Please try again.")
        return text
    except GeminiConnectionError:
        raise
    except Exception as exc:
        raise GeminiConnectionError(_format_gemini_error(exc)) from exc
