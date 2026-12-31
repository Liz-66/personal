"""英音口语练习 MVP · FastAPI 入口。

链路：录音 → ASR+发音评测 → LLM 结构化纠错+对话 → 复盘卡 + TTS 英音播报。
状态机：脚本主线（按场景逐级推进）→ 自由延伸。
"""
from __future__ import annotations

import uuid
from typing import Any

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, JSONResponse, StreamingResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from app import config
from app.scenarios import get_scenario, list_scenarios
from app.services import asr, demo, llm, tts

app = FastAPI(title="英音口语教练 MVP")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# 内存会话表（MVP 足够；后续迁 Redis/DB）
SESSIONS: dict[str, dict[str, Any]] = {}


class StartRequest(BaseModel):
    version: str = "adult"
    scenario_id: str = ""


class TTSRequest(BaseModel):
    text: str
    version: str = "adult"


@app.get("/api/health")
def health():
    return {"ok": True, "services": config.services_status()}


@app.get("/api/config")
def get_config():
    return {
        "versions": [
            {
                "key": v.key,
                "label": v.label,
                "cefr": v.cefr,
                "feedback_language": v.feedback_language,
                "ui_theme": v.ui_theme,
            }
            for v in config.VERSION_CONFIGS.values()
        ],
        "services": config.services_status(),
        "samples": {
            k: demo.demo_samples(k) for k in config.VERSION_CONFIGS
        },
    }


@app.get("/api/scenarios")
def scenarios(version: str = "adult"):
    return {"version": version, "scenarios": list_scenarios(version)}


@app.post("/api/session/start")
def session_start(req: StartRequest):
    sid = uuid.uuid4().hex[:12]
    scenario = get_scenario(req.scenario_id)
    SESSIONS[sid] = {
        "version": req.version,
        "scenario": scenario,
        "step": 0,
        "mode": "script",  # script -> free
        "history": [],
    }
    steps = scenario["steps"]
    first = steps[0] if steps else None
    return {
        "session_id": sid,
        "version": req.version,
        "scenario": {
            "id": scenario["id"],
            "title": scenario["title"],
            "subtitle": scenario["subtitle"],
            "total_steps": len(steps),
        },
        "ai_prompt": first["prompt"] if first else scenario["free_prompt"],
        "hint": first["hint"] if first else "",
        "step": 0,
        "mode": "script",
        "ai_audio": tts.synthesize(first["prompt"], config.get_version_config(req.version)) if first else None,
        "demo": config.services_status()["demo_mode"],
    }


@app.post("/api/tts")
def synthesize_tts(req: TTSRequest):
    audio = tts.synthesize(req.text, config.get_version_config(req.version))
    return JSONResponse({"audio": audio})


@app.post("/api/turn")
async def turn(request: Request):
    """单句处理：multipart(form) 或 application/json。

    以 SSE 流式返回若干事件，前端边收边渲染，体验更顺滑：
      event: transcript  -> 转写与发音分
      event: review      -> 结构化纠错 + 对话回复
      event: audio       -> 英音播报 base64
      event: done        -> 会话状态更新
    """
    ctype = request.headers.get("content-type", "")
    if "multipart/form-data" in ctype:
        form = await request.form()
        session_id = str(form.get("session_id", ""))
        audio_b64 = str(form.get("audio") or "")
        mime_type = str(form.get("mime_type") or "audio/webm")
        free_text = form.get("free_text")
        turn_index = int(form.get("turn_index") or 0)
    else:
        body = await request.json()
        session_id = body.get("session_id", "")
        audio_b64 = body.get("audio") or ""
        mime_type = body.get("mime_type", "audio/webm")
        free_text = body.get("free_text")
        turn_index = int(body.get("turn_index") or 0)

    sess = SESSIONS.get(session_id)
    if not sess:
        return JSONResponse({"error": "session not found"}, status_code=404)

    version = sess["version"]
    vcfg = config.get_version_config(version)
    scenario = sess["scenario"]
    steps = scenario["steps"]

    # 当前轮的目标句（用于发音评测参考 & LLM 语境）
    target = ""
    if sess["mode"] == "script" and sess["step"] < len(steps):
        target = steps[sess["step"]].get("expected", "")

    asr_result = asr.transcribe(
        audio_b64 or None,
        version=version,
        mime_type=mime_type,
        reference_text=target,
        free_text=str(free_text) if free_text else None,
        turn_index=turn_index,
    )
    transcript = asr_result["text"]

    llm_result = llm.correct_and_reply(
        transcript,
        vcfg,
        target_sentence=target,
        history=sess["history"],
        free_text=str(free_text) if free_text else None,
    )

    # 决定下一轮（脚本主线推进 → 结束后进入自由延伸）
    sess["step"] += 1
    if sess["mode"] == "script" and sess["step"] < len(steps):
        nxt = steps[sess["step"]]
        ai_reply = llm_result.get("ai_reply") or nxt["prompt"]
        next_prompt = nxt["prompt"]
        hint = nxt["hint"]
        finished = False
    elif sess["mode"] == "script":
        sess["mode"] = "free"
        ai_reply = llm_result.get("ai_reply") or scenario["free_prompt"]
        next_prompt = scenario["free_prompt"]
        hint = ""
        finished = True
    else:
        ai_reply = llm_result.get("ai_reply") or "That's great! Tell me more."
        next_prompt = ""
        hint = ""
        finished = False

    sess["history"].append({"user": transcript, "ai": ai_reply})

    review = {
        "transcript": transcript,
        "errors": llm_result.get("errors", []),
        "corrected": llm_result.get("corrected", transcript),
        "better": llm_result.get("better", ""),
        "praise": llm_result.get("praise", ""),
        "pronunciation": asr_result["pronunciation"],
    }
    ai_audio = tts.synthesize(ai_reply, vcfg)

    import asyncio
    import json

    async def stream():
        def emit(event: str, payload: dict):
            return f"event: {event}\ndata: {json.dumps(payload, ensure_ascii=False)}\n\n"

        yield emit("transcript", {"transcript": transcript,
                                  "pronunciation": asr_result["pronunciation"],
                                  "demo": asr_result["demo"]})
        await asyncio.sleep(0.05)
        yield emit("review", {"review": review, "ai_reply": ai_reply,
                              "demo": llm_result.get("demo", False)})
        await asyncio.sleep(0.05)
        yield emit("audio", {"audio": ai_audio, "ai_reply": ai_reply})
        await asyncio.sleep(0.02)
        yield emit("done", {
            "mode": sess["mode"],
            "step": sess["step"],
            "total_steps": len(steps),
            "next_prompt": next_prompt,
            "hint": hint,
            "script_finished": finished,
        })

    return StreamingResponse(stream(), media_type="text/event-stream")


# 托管构建好的前端（单端口启动）
FRONTEND_DIST = "../../frontend/dist"
import os
_dist_path = os.path.abspath(os.path.join(os.path.dirname(__file__), FRONTEND_DIST))
if os.path.isdir(_dist_path):
    app.mount("/assets", StaticFiles(directory=os.path.join(_dist_path, "assets")), name="assets")

    @app.get("/")
    def index():
        return FileResponse(os.path.join(_dist_path, "index.html"))

    @app.get("/manifest.webmanifest")
    def manifest():
        return FileResponse(os.path.join(_dist_path, "manifest.webmanifest"))
