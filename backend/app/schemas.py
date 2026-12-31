"""API 数据结构定义。"""
from __future__ import annotations

from typing import Any, Optional
from pydantic import BaseModel, Field


class ErrorItem(BaseModel):
    type: str = Field(description="错误类型：语法/时态/用词/搭配/得体/发音")
    fragment: str = Field(description="错误片段")
    explanation: str = Field(description="简短说明")
    suggestion: str = Field(description="改法")


class Pronunciation(BaseModel):
    score: Optional[float] = None          # 0-100 准确度
    fluency: Optional[float] = None
    completeness: Optional[float] = None
    words: list[dict[str, Any]] = Field(default_factory=list)  # 问题词/音素
    assessed: bool = False


class Review(BaseModel):
    transcript: str = ""                   # ASR 转写原句
    errors: list[ErrorItem] = Field(default_factory=list)
    corrected: str = ""                    # 纠正后的句子
    better: str = ""                       # 更地道/更得体的表达
    pronunciation: Pronunciation = Field(default_factory=Pronunciation)
    praise: str = ""                       # 启蒙版鼓励语


class RunRequest(BaseModel):
    session_id: str
    version: str = "adult"
    scenario_id: str = ""
    audio: Optional[str] = None            # base64 编码的音频（webm/ogg/wav）
    free_text: Optional[str] = None        # 无音频时的文本输入（调试/降级）
    turn_index: int = 0


class RunResponse(BaseModel):
    session_id: str
    version: str
    review: Review
    ai_reply: str
    ai_audio: Optional[str] = None         # base64 mp3，demo 模式下可能为空
    ai_audio_url: Optional[str] = None
    done: bool = False                     # 脚本主线是否结束
    next_prompt: Optional[str] = None      # 下一轮提示
    demo: bool = False
