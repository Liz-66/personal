"""演示模式数据：无 API Key 时提供真实感强的逐句复盘样例。

前端可点「示例句」直接体验，或录音后由演示逻辑匹配一句样例转写。
"""
from __future__ import annotations

import random
from typing import Any

# 每个样例： learners 说的句子 + 结构化纠错
DEMO_UTTERANCES: dict[str, list[dict[str, Any]]] = {
    "adult": [
        {
            "transcript": "I am agree with you, and I think we can make it more cheaper.",
            "errors": [
                {
                    "type": "搭配 / 语法",
                    "fragment": "I am agree",
                    "explanation": "agree 是动词，前面不加 be 动词。",
                    "suggestion": "I agree",
                },
                {
                    "type": "比较级",
                    "fragment": "more cheaper",
                    "explanation": "cheaper 已是比较级，不需要再加 more。",
                    "suggestion": "cheaper",
                },
            ],
            "corrected": "I agree with you, and I think we can make it cheaper.",
            "better": "I completely agree — I think we could make it more cost-effective.",
            "pronunciation": {"score": 84.0, "fluency": 82.0, "completeness": 96.0,
                              "words": [{"word": "cheaper", "score": 72.0,
                                         "note": "/ˈtʃiːpə/ 注意 /p/ 不要读成 /b/"}]},
        },
        {
            "transcript": "I have 5 years old experience in this area and I am responsible by the sales.",
            "errors": [
                {
                    "type": "地道表达",
                    "fragment": "I have 5 years old experience",
                    "explanation": "表达年限经验用 5 years of experience，不用 years old。",
                    "suggestion": "I have 5 years of experience",
                },
                {
                    "type": "介词搭配",
                    "fragment": "responsible by",
                    "explanation": "固定搭配是 responsible for。",
                    "suggestion": "responsible for",
                },
            ],
            "corrected": "I have 5 years of experience in this area and I am responsible for sales.",
            "better": "I've spent five years in this field, and I currently oversee the sales team.",
            "pronunciation": {"score": 81.0, "fluency": 79.0, "completeness": 95.0,
                              "words": [{"word": "responsible", "score": 70.0,
                                         "note": "重音在 /rɪˈspɒnsəbl/ 第二音节"}]},
        },
        {
            "transcript": "We can delivery the report until Friday afternoon.",
            "errors": [
                {
                    "type": "词性",
                    "fragment": "can delivery",
                    "explanation": "情态动词后需要动词原形 deliver，delivery 是名词。",
                    "suggestion": "can deliver",
                },
                {
                    "type": "介词",
                    "fragment": "until Friday",
                    "explanation": "表示「不晚于周五」用 by Friday；until 强调持续到某时。",
                    "suggestion": "by Friday",
                },
            ],
            "corrected": "We can deliver the report by Friday afternoon.",
            "better": "We'll have the report with you by Friday afternoon at the latest.",
            "pronunciation": {"score": 87.0, "fluency": 85.0, "completeness": 98.0,
                              "words": [{"word": "deliver", "score": 76.0,
                                         "note": "英音 /dɪˈlɪvə/ 词尾 /ə/ 轻读"}]},
        },
    ],
    "kids": [
        {
            "transcript": "My name are Lily and I is happy.",
            "errors": [
                {
                    "type": "be 动词",
                    "fragment": "My name are / I is",
                    "explanation": "My name 用 is，I 用 am。记住：I am, name is。",
                    "suggestion": "My name is ... and I am ...",
                },
            ],
            "corrected": "My name is Lily and I am happy.",
            "better": "",
            "praise": "Great job telling me your name! 说得很棒！",
            "pronunciation": {"score": 88.0, "fluency": 86.0, "completeness": 100.0,
                              "words": [{"word": "happy", "score": 78.0,
                                         "note": "/ˈhæpi/ 中间的 /p/ 要轻轻送出"}]},
        },
        {
            "transcript": "It is a dog. Dog say woof woof.",
            "errors": [
                {
                    "type": "动词",
                    "fragment": "Dog say",
                    "explanation": "一只小狗是单数，要说 says，还可以加 a：A dog says ...",
                    "suggestion": "A dog says",
                },
            ],
            "corrected": "It is a dog. A dog says woof woof.",
            "better": "",
            "praise": "Wow, you know the dog's sound! 太厉害啦！",
            "pronunciation": {"score": 90.0, "fluency": 89.0, "completeness": 100.0,
                              "words": []},
        },
        {
            "transcript": "The sky is blue and banana is yellow.",
            "errors": [
                {
                    "type": "冠词",
                    "fragment": "banana is",
                    "explanation": "说一根香蕉时，前面加 a：A banana is yellow.",
                    "suggestion": "A banana is",
                },
            ],
            "corrected": "The sky is blue and a banana is yellow.",
            "better": "",
            "praise": "Beautiful colours! 颜色说得真清楚！",
            "pronunciation": {"score": 86.0, "fluency": 85.0, "completeness": 100.0,
                              "words": [{"word": "yellow", "score": 77.0,
                                         "note": "英音 /ˈjeləʊ/ 结尾是 /əʊ/，不是 /oʊ/"}]},
        },
    ],
}


def demo_samples(version: str) -> list[dict[str, str]]:
    return [
        {"text": u["transcript"], "label": f"示例 {i + 1}"}
        for i, u in enumerate(DEMO_UTTERANCES.get(version, DEMO_UTTERANCES["adult"]))
    ]


def find_demo_utterance(version: str, text: str | None) -> dict[str, Any]:
    """匹配样例句；若用户输入了自定义文本且不匹配，则基于原文做轻量复盘。"""
    pool = DEMO_UTTERANCES.get(version, DEMO_UTTERANCES["adult"])
    if text:
        norm = text.strip().lower()
        for u in pool:
            if u["transcript"].strip().lower() == norm:
                return u
        # 自定义输入：保留用户原句，做启发式检查 + 模拟发音分
        return _heuristic_utterance(version, text.strip())
    return random.choice(pool)


_COMMON_FIXES = [
    ("i am agree", "I am agree", "I agree", "agree 是动词，前面不加 be 动词"),
    ("more cheaper", "more cheaper", "cheaper", "cheaper 已是比较级，不再加 more"),
    ("i is", "I is", "I am", "第一人称 I 搭配 am"),
    ("he go", "He go", "He goes", "第三人称单数动词加 -es"),
    ("responsible by", "responsible by", "responsible for", "固定搭配是 responsible for"),
    ("i have 5 years old", "have 5 years old", "have 5 years of", "年限经验用 years of experience"),
]


def _heuristic_utterance(version: str, text: str) -> dict[str, Any]:
    low = text.lower()
    errors = []
    corrected = text
    for needle, frag, fix, exp in _COMMON_FIXES:
        if needle in low:
            errors.append({"type": "表达", "fragment": frag, "explanation": exp, "suggestion": fix})
            corrected = corrected.replace(frag, fix)
    if version == "kids":
        praise = "Well done! 你说得真棒！" if not errors else "Good try! 再改一点点就更棒啦！"
        better = ""
    else:
        praise = ""
        better = "" if not errors else corrected
    pron = {
        "score": round(random.uniform(82, 91), 1),
        "fluency": round(random.uniform(80, 90), 1),
        "completeness": 100.0,
        "words": [],
    }
    return {
        "transcript": text,
        "errors": errors,
        "corrected": corrected,
        "better": better,
        "praise": praise,
        "pronunciation": pron,
    }
