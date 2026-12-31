"""国产大模型：一次调用同时产出「逐句结构化纠错」+「对话回复」。

使用 OpenAI 兼容接口（DeepSeek / 通义 / 混元均可），强制 JSON 输出。
无 Key 时返回演示样例。
"""
from __future__ import annotations

import json
import logging
from typing import Any

import httpx

from app import config
from app.config import VersionConfig
from app.services import demo

log = logging.getLogger("llm")

SYSTEM_TEMPLATE = """You are an English speaking coach running a {label} lesson (British English, en-GB).

PERSONA & TONE
{persona}
Tone: {tone}. Target level: {cefr}.

CORRECTION POLICY
{correction_strictness}

FEEDBACK LANGUAGE
{feedback_language}

CONTEXT
The learner just said: "{transcript}"
{target_line}
{history_line}

TASK — return ONLY a valid JSON object with this exact shape:
{{
  "errors": [
    {{"type": "错误类型(如 语法/时态/用词/搭配/得体/冠词)",
      "fragment": "原句中出错的片段",
      "explanation": "简短中文解释，通俗易懂",
      "suggestion": "正确写法"}}
  ],
  "corrected": "把原句改写成语法正确的完整句子",
  "better": "{better_rule}",
  "praise": "一句简短鼓励（幼儿版必填，商务版可留空）",
  "ai_reply": "以人设身份用英式英语自然回应，1-3 句，并提一个后续问题"
}}

Rules:
- If the sentence is correct, "errors" should be an empty list and "corrected" equals the original.
- Do not invent errors. Only correct genuine mistakes.
- Keep explanations short and friendly.
- "ai_reply" must be in English (en-GB style), never Chinese.
"""


def _history_text(history: list[dict[str, str]]) -> str:
    if not history:
        return ""
    lines = [f"- Learner: {h.get('user', '')}" for h in history[-4:]]
    return "Recent turns:\n" + "\n".join(lines)


def correct_and_reply(
    transcript: str,
    version_cfg: VersionConfig,
    *,
    target_sentence: str = "",
    history: list[dict[str, str]] | None = None,
    free_text: str | None = None,
) -> dict[str, Any]:
    """返回纠错 + 对话回复 dict；演示模式带 demo=True。"""
    if not config.LLM_API_KEY:
        return _demo_result(transcript, version_cfg, free_text)

    target_line = f"Expected / target sentence for this turn: \"{target_sentence}\"" if target_sentence else ""
    better_rule = (
        "留空字符串 \"\"（幼儿版不需要更地道版本）"
        if version_cfg.key == "kids"
        else "一个更自然、更得体的商务英文表达；如无必要可留空"
    )
    system = SYSTEM_TEMPLATE.format(
        label=version_cfg.label,
        persona=version_cfg.persona,
        tone=version_cfg.tone,
        cefr=version_cfg.cefr,
        correction_strictness=version_cfg.correction_strictness,
        feedback_language=version_cfg.feedback_language,
        transcript=transcript,
        target_line=target_line,
        history_line=_history_text(history or []),
        better_rule=better_rule,
    )

    try:
        with httpx.Client(timeout=40) as client:
            resp = client.post(
                f"{config.LLM_BASE_URL.rstrip('/')}/chat/completions",
                headers={
                    "Authorization": f"Bearer {config.LLM_API_KEY}",
                    "Content-Type": "application/json",
                },
                json={
                    "model": config.LLM_MODEL,
                    "messages": [{"role": "system", "content": system}],
                    "temperature": 0.4,
                    "response_format": {"type": "json_object"},
                },
            )
            resp.raise_for_status()
            content = resp.json()["choices"][0]["message"]["content"]
        data = json.loads(content)
        data["demo"] = False
        return data
    except Exception as exc:  # noqa: BLE001
        log.exception("LLM call failed, falling back to demo: %s", exc)
        return _demo_result(transcript, version_cfg, free_text)


def _demo_result(
    transcript: str, version_cfg: VersionConfig, free_text: str | None
) -> dict[str, Any]:
    sample = demo.find_demo_utterance(version_cfg.key, free_text or transcript)
    return {
        "errors": sample["errors"],
        "corrected": sample["corrected"],
        "better": sample.get("better", ""),
        "praise": sample.get("praise", ""),
        "ai_reply": "",  # 由路由按脚本主线填充
        "demo": True,
    }
