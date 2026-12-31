"""ASR + 音素级发音评测（Azure Speech en-GB）。

- 真实模式：POST Azure Speech STT REST，附带 pronunciation-assessment 参数，
  一次调用同时拿到转写文本、词级时间戳、音素/词级发音分数。
- 演示模式：返回演示样例的转写与发音分。
"""
from __future__ import annotations

import base64
import json
import logging
from typing import Any

import httpx

from app import config
from app.services import demo

log = logging.getLogger("asr")

STT_URL = "https://{region}.stt.speech.microsoft.com/speech/recognition/conversation/cognitiveservices/v1"


def _pronunciation_header(reference_text: str) -> str:
    payload = {
        "referenceText": reference_text,
        "gradingSystem": "HundredMark",
        "granularity": "Phoneme",
        "dimension": "Comprehensive",
        "enableMiscue": True,
    }
    return base64.b64encode(json.dumps(payload).encode("utf-8")).decode("ascii")


def _parse_azure_response(data: dict[str, Any]) -> tuple[str, dict[str, Any]]:
    text = data.get("DisplayText") or data.get("RecognizedPhrase") or ""
    pron: dict[str, Any] = {"assessed": True, "words": []}
    pa = (data.get("PronunciationAssessment") or {})
    pron["score"] = pa.get("AccuracyScore")
    pron["fluency"] = pa.get("FluencyScore")
    pron["completeness"] = pa.get("CompletenessScore")

    # 收集发音偏弱的词/音素，供复盘卡角标展开
    for word in data.get("Words") or []:
        wscore = (word.get("PronunciationAssessment") or {}).get("AccuracyScore")
        if wscore is None:
            continue
        if wscore < 80:
            phonemes = []
            for ph in word.get("Phonemes") or []:
                pscore = (ph.get("PronunciationAssessment") or {}).get("AccuracyScore")
                if pscore is not None and pscore < 80:
                    phonemes.append({"phoneme": ph.get("Phoneme"), "score": pscore})
            pron["words"].append({
                "word": word.get("Word"),
                "score": wscore,
                "phonemes": phonemes,
            })
    return text, pron


def transcribe(
    audio_b64: str | None,
    *,
    version: str = "adult",
    mime_type: str = "audio/webm",
    reference_text: str = "",
    free_text: str | None = None,
    turn_index: int = 0,
) -> dict[str, Any]:
    """返回 {"text": str, "pronunciation": dict, "demo": bool}"""
    real_ready = bool(config.AZURE_SPEECH_KEY and config.AZURE_SPEECH_REGION)

    if not real_ready or not audio_b64:
        sample = demo.find_demo_utterance(version, free_text)
        pron = sample["pronunciation"]
        return {
            "text": sample["transcript"],
            "pronunciation": {**pron, "assessed": True, "words": pron["words"]},
            "demo": True,
        }

    try:
        audio_bytes = base64.b64decode(audio_b64)
        url = STT_URL.format(region=config.AZURE_SPEECH_REGION)
        params = {"language": "en-GB"}
        if reference_text:
            params["pronunciation-assessment"] = _pronunciation_header(reference_text)
        headers = {
            "Ocp-Apim-Subscription-Key": config.AZURE_SPEECH_KEY,
            "Content-Type": mime_type,
            "Accept": "application/json",
        }
        with httpx.Client(timeout=30) as client:
            resp = client.post(url, params=params, headers=headers, content=audio_bytes)
            resp.raise_for_status()
            data = resp.json()
        text, pron = _parse_azure_response(data)
        return {"text": text, "pronunciation": pron, "demo": False}
    except Exception as exc:  # noqa: BLE001
        log.exception("Azure ASR failed, falling back to demo: %s", exc)
        sample = demo.find_demo_utterance(version, free_text)
        pron = sample["pronunciation"]
        return {
            "text": sample["transcript"],
            "pronunciation": {**pron, "assessed": True, "words": pron["words"]},
            "demo": True,
        }
