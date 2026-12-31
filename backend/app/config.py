"""全局配置与双版本配置表。

设计原则：一套引擎，两套配置。新增版本只需加一条 VERSION_CONFIGS。
"""
from __future__ import annotations

import os
from dataclasses import dataclass, field, asdict
from dotenv import load_dotenv

load_dotenv()

AZURE_SPEECH_KEY = os.getenv("AZURE_SPEECH_KEY", "").strip()
AZURE_SPEECH_REGION = os.getenv("AZURE_SPEECH_REGION", "").strip()
AZURE_VOICE_ADULT = os.getenv("AZURE_VOICE_ADULT", "en-GB-RyanNeural").strip()
AZURE_VOICE_KIDS = os.getenv("AZURE_VOICE_KIDS", "en-GB-LibbyNeural").strip()

LLM_API_KEY = os.getenv("LLM_API_KEY", "").strip()
LLM_BASE_URL = os.getenv("LLM_BASE_URL", "https://api.deepseek.com/v1").strip()
LLM_MODEL = os.getenv("LLM_MODEL", "deepseek-chat").strip()


@dataclass
class VersionConfig:
    key: str
    label: str
    persona: str
    cefr: str
    voice: str
    speech_rate: str          # SSML rate，如 "-10%"
    correction_strictness: str
    feedback_language: str    # 纠错说明使用的语言
    allow_chinese_hint: bool
    tone: str
    ui_theme: dict = field(default_factory=dict)


VERSION_CONFIGS: dict[str, VersionConfig] = {
    "adult": VersionConfig(
        key="adult",
        label="成人商务口语",
        persona=(
            "You are a polite, concise British business professional chatting with a "
            "non-native English speaker in a work context. Use natural en-GB business "
            "English, keep turns short (1-3 sentences), and ask one follow-up question "
            "to keep the conversation moving."
        ),
        cefr="B1-C1",
        voice=AZURE_VOICE_ADULT,
        speech_rate="+0%",
        correction_strictness=(
            "Correct grammar, tense, word choice, collocation, and pragmatic "
            "appropriateness / politeness for a business setting. Always provide a "
            "corrected sentence AND a more natural / more professional alternative."
        ),
        feedback_language="英文为主，关键术语可附中文",
        allow_chinese_hint=True,
        tone="professional, respectful, concise",
        ui_theme={"accent": "#8C6A3F", "bg": "#F7F2E8", "bubble_ai": "#EFE6D5"},
    ),
    "kids": VersionConfig(
        key="kids",
        label="幼儿启蒙口语",
        persona=(
            "You are a warm, playful British English buddy for young children (age 3-6). "
            "Use very short, simple en-GB sentences with common words, lots of encouragement, "
            "and fun topics (animals, colours, toys, food). Ask one easy question at a time. "
            "Never use complex grammar or long sentences."
        ),
        cefr="Pre-A1 / 启蒙词表",
        voice=AZURE_VOICE_KIDS,
        speech_rate="-15%",
        correction_strictness=(
            "Be gentle and encouraging. Only correct the ONE most important error, using "
            "simple words. Praise what the child got right first. No formal grammar terms, "
            "no more than 2 short correction points, and give a friendly Chinese hint."
        ),
        feedback_language="中文为主 + 简单英文例句",
        allow_chinese_hint=True,
        tone="warm, playful, encouraging, simple",
        ui_theme={"accent": "#D98A5B", "bg": "#FFF8EF", "bubble_ai": "#FFEDD9"},
    ),
}


def get_version_config(key: str) -> VersionConfig:
    return VERSION_CONFIGS.get(key, VERSION_CONFIGS["adult"])


def services_status() -> dict:
    """返回各服务是否处于真实模式，供前端展示。"""
    return {
        "asr": bool(AZURE_SPEECH_KEY and AZURE_SPEECH_REGION),
        "pronunciation": bool(AZURE_SPEECH_KEY and AZURE_SPEECH_REGION),
        "tts": bool(AZURE_SPEECH_KEY and AZURE_SPEECH_REGION),
        "llm": bool(LLM_API_KEY),
        "demo_mode": not bool(
            AZURE_SPEECH_KEY and AZURE_SPEECH_REGION and LLM_API_KEY
        ),
    }
