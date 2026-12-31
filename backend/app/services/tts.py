"""Azure Speech TTS（en-GB）：按版本切音色与语速。

无 Key 或失败时返回 None，前端自动降级到浏览器 Web Speech API 的 en-GB 语音。
"""
from __future__ import annotations

import base64
import logging
from xml.sax.saxutils import escape

import httpx

from app import config
from app.config import VersionConfig

log = logging.getLogger("tts")

TTS_URL = "https://{region}.tts.speech.microsoft.com/cognitiveservices/v1"


def synthesize(text: str, version_cfg: VersionConfig) -> str | None:
    """返回 base64 mp3；不可用时返回 None。"""
    if not (config.AZURE_SPEECH_KEY and config.AZURE_SPEECH_REGION):
        return None
    if not text.strip():
        return None

    ssml = (
        "<speak version='1.0' xmlns='http://www.w3.org/2001/10/Synthesis' "
        "xml:lang='en-GB'>"
        f"<voice name='{escape(version_cfg.voice)}'>"
        f"<prosody rate='{escape(version_cfg.speech_rate)}'>"
        f"{escape(text)}"
        "</prosody></voice></speak>"
    )
    try:
        url = TTS_URL.format(region=config.AZURE_SPEECH_REGION)
        headers = {
            "Ocp-Apim-Subscription-Key": config.AZURE_SPEECH_KEY,
            "Content-Type": "application/ssml+xml",
            "X-Microsoft-OutputFormat": "audio-24khz-48kbitrate-mono-mp3",
        }
        with httpx.Client(timeout=30) as client:
            resp = client.post(url, headers=headers, content=ssml.encode("utf-8"))
            resp.raise_for_status()
        return base64.b64encode(resp.content).decode("ascii")
    except Exception as exc:  # noqa: BLE001
        log.exception("Azure TTS failed: %s", exc)
        return None
