"""脚本场景库：主线按场景逐级推进，完成后可自由延伸。"""
from __future__ import annotations

SCENARIOS: dict[str, dict] = {
    # ================= 成人商务 =================
    "adult_meeting": {
        "id": "adult_meeting",
        "version": "adult",
        "title": "会议自我介绍",
        "subtitle": "Introduce yourself in a team meeting",
        "icon": "briefcase",
        "steps": [
            {
                "prompt": "Let's start with a quick introduction. Could you tell the team your name and your role?",
                "hint": "例：I'm ... and I work as ...",
                "expected": "I'm Alex and I work as a product manager.",
            },
            {
                "prompt": "Nice to meet you. What are you working on this quarter?",
                "hint": "例：I'm currently working on ...",
                "expected": "I'm currently working on the launch of our new mobile app.",
            },
            {
                "prompt": "That sounds interesting. What is the biggest challenge you are facing right now?",
                "hint": "例：The main challenge is ...",
                "expected": "The main challenge is coordinating with the engineering team.",
            },
        ],
        "free_prompt": "Great work. We can now chat freely about your work — what would you like to talk about next?",
    },
    "adult_client": {
        "id": "adult_client",
        "version": "adult",
        "title": "客户电话沟通",
        "subtitle": "Handle a call with a client",
        "icon": "phone",
        "steps": [
            {
                "prompt": "Good morning, thank you for taking my call. Could you confirm the delivery date?",
                "hint": "例：We can deliver it by ...",
                "expected": "We can confirm delivery by the end of next week.",
            },
            {
                "prompt": "I see. And is there any flexibility on the price if we increase the order?",
                "hint": "例：We could offer a discount if ...",
                "expected": "We could offer a five percent discount for a larger order.",
            },
            {
                "prompt": "Understood. Could you send over a revised quotation by email?",
                "hint": "例：Of course, I'll send it ...",
                "expected": "Of course, I'll send the revised quotation this afternoon.",
            },
        ],
        "free_prompt": "Shall we go over any other details, or is there anything else you'd like to discuss?",
    },
    "adult_smalltalk": {
        "id": "adult_smalltalk",
        "version": "adult",
        "title": "茶水间闲聊",
        "subtitle": "Polite small talk at the office",
        "icon": "coffee",
        "steps": [
            {
                "prompt": "Hi! Have you had a chance to get to know the team yet?",
                "hint": "例：Yes, I've met ...",
                "expected": "Yes, I've met a few colleagues and everyone is very friendly.",
            },
            {
                "prompt": "How are you finding the commute these days?",
                "hint": "例：It's about ... minutes",
                "expected": "It takes about thirty minutes by underground, which is fine.",
            },
        ],
        "free_prompt": "Feel free to carry the conversation in any direction you like.",
    },
    "adult_scheduling": {
        "id": "adult_scheduling",
        "version": "adult",
        "title": "预约会议",
        "subtitle": "Scheduling a meeting",
        "icon": "calendar",
        "steps": [
            {
                "prompt": "Hi, I'd like to arrange a meeting with the client next week. Are you free on Tuesday?",
                "hint": "例：Tuesday morning works well for me.",
                "expected": "Tuesday morning works well for me.",
            },
            {
                "prompt": "Shall we say ten o'clock, and I'll book the meeting room?",
                "hint": "例：That suits me, thanks.",
                "expected": "That suits me perfectly, thank you.",
            },
            {
                "prompt": "I'll send a calendar invite with the agenda this afternoon.",
                "hint": "例：Sounds good, I'll look out for it.",
                "expected": "Sounds good, I'll look out for it.",
            },
        ],
        "free_prompt": "Is there anything else you'd like to add to the agenda before I send it?",
    },
    "adult_reporting": {
        "id": "adult_reporting",
        "version": "adult",
        "title": "汇报进度",
        "subtitle": "Giving a status update",
        "icon": "chart",
        "steps": [
            {
                "prompt": "Let's go through the project status. Where are we with the launch?",
                "hint": "例：We're on track to ...",
                "expected": "We're on track to launch by the end of the month.",
            },
            {
                "prompt": "Good. Are there any blockers I should know about?",
                "hint": "例：The main issue is ...",
                "expected": "The main issue is that we're still waiting on the designs.",
            },
            {
                "prompt": "Understood. What do you need from me to move things forward?",
                "hint": "例：Could you ...?",
                "expected": "Could you chase up the design team before Friday?",
            },
        ],
        "free_prompt": "Feel free to walk me through any other part of the project in more detail.",
    },
    "adult_negotiating": {
        "id": "adult_negotiating",
        "version": "adult",
        "title": "议价谈判",
        "subtitle": "Negotiating terms and price",
        "icon": "handshake",
        "steps": [
            {
                "prompt": "Thanks for the proposal. Is there any flexibility on the price?",
                "hint": "例：We could offer ... if ...",
                "expected": "We could offer a five percent discount if you sign for a full year.",
            },
            {
                "prompt": "That's helpful. What about the payment terms?",
                "hint": "例：We usually ask for ...",
                "expected": "We usually ask for payment within thirty days of the invoice.",
            },
            {
                "prompt": "I see. And what if we needed to end the contract early?",
                "hint": "例：There's a notice period of ...",
                "expected": "There's a notice period of one month, with no early exit fee.",
            },
        ],
        "free_prompt": "Shall we go over any other terms, or is there a point you'd like to revisit?",
    },
    "adult_complaint": {
        "id": "adult_complaint",
        "version": "adult",
        "title": "处理投诉",
        "subtitle": "Handling a complaint politely",
        "icon": "shield",
        "steps": [
            {
                "prompt": "I'm afraid the delivery arrived two days late and one box was damaged.",
                "hint": "例：I'm very sorry to hear that. Let me ...",
                "expected": "I'm very sorry to hear that. Let me look into it straight away.",
            },
            {
                "prompt": "Can you tell me what you'll do to put this right?",
                "hint": "例：We'll replace ... and ...",
                "expected": "We'll send a replacement free of charge and refund the delivery fee.",
            },
            {
                "prompt": "I'd appreciate an update by tomorrow.",
                "hint": "例：Of course, I'll ...",
                "expected": "Of course, I'll email you with an update by tomorrow morning.",
            },
        ],
        "free_prompt": "Is there anything further I can do to resolve the matter for you?",
    },
    "adult_interview": {
        "id": "adult_interview",
        "version": "adult",
        "title": "求职面试",
        "subtitle": "A job interview in English",
        "icon": "user",
        "steps": [
            {
                "prompt": "Could you tell me a little about yourself and your experience?",
                "hint": "例：I've worked in ... for ... years.",
                "expected": "I've worked in marketing for five years, mainly in B2B roles.",
            },
            {
                "prompt": "What interests you about this particular position?",
                "hint": "例：I'm drawn to ...",
                "expected": "I'm drawn to the chance to lead a small, international team.",
            },
            {
                "prompt": "Where do you see yourself in three years' time?",
                "hint": "例：I hope to ...",
                "expected": "I hope to have taken on more strategic responsibility within the company.",
            },
        ],
        "free_prompt": "Do you have any questions about the role, the team, or the company?",
    },
    "adult_followup": {
        "id": "adult_followup",
        "version": "adult",
        "title": "跟进确认",
        "subtitle": "Following up and confirming details",
        "icon": "mail",
        "steps": [
            {
                "prompt": "Just following up on the documents I sent last week. Did you get a chance to review them?",
                "hint": "例：Yes, I did. I have a few comments ...",
                "expected": "Yes, I did, and I have a few comments to go through with you.",
            },
            {
                "prompt": "Great. Could you confirm whether the figures are final?",
                "hint": "例：Almost, but ...",
                "expected": "Almost, but we're waiting on one last number from finance.",
            },
            {
                "prompt": "No problem. Send me the updated version when you have it.",
                "hint": "例：Will do, by ...",
                "expected": "Will do — I'll get it over to you by Thursday afternoon.",
            },
        ],
        "free_prompt": "Let me know if there's anything else you need from my side.",
    },
    "adult_travel": {
        "id": "adult_travel",
        "version": "adult",
        "title": "差旅安排",
        "subtitle": "Business travel and logistics",
        "icon": "plane",
        "steps": [
            {
                "prompt": "I'm travelling to London for the conference. Could you book a hotel near the venue?",
                "hint": "例：Of course. How many nights ...?",
                "expected": "Of course. How many nights will you be staying?",
            },
            {
                "prompt": "Two nights, checking in on the twelfth. I'd prefer somewhere quiet.",
                "hint": "例：I'll look for ...",
                "expected": "I'll look for a quiet hotel within walking distance of the venue.",
            },
            {
                "prompt": "Also, please book a return train from Paddington on the fourteenth.",
                "hint": "例：Certainly, I'll ...",
                "expected": "Certainly, I'll book an off-peak return and email you the ticket.",
            },
        ],
        "free_prompt": "Is there anything else you'd like me to arrange for the trip?",
    },
    # ================= 幼儿启蒙 =================
    "kids_hello": {
        "id": "kids_hello",
        "version": "kids",
        "title": "打招呼",
        "subtitle": "Hello and how are you?",
        "icon": "sun",
        "steps": [
            {
                "prompt": "Hello! What's your name?",
                "hint": "例：My name is ...",
                "expected": "My name is Lily.",
            },
            {
                "prompt": "Nice to meet you! How are you today?",
                "hint": "例：I'm happy!",
                "expected": "I'm happy, thank you!",
            },
            {
                "prompt": "Yay! Can you say goodbye to me?",
                "hint": "例：Goodbye!",
                "expected": "Goodbye!",
            },
        ],
        "free_prompt": "Let's play! What would you like to talk about?",
    },
    "kids_animals": {
        "id": "kids_animals",
        "version": "kids",
        "title": "小动物",
        "subtitle": "Animals and sounds",
        "icon": "paw",
        "steps": [
            {
                "prompt": "Look! What animal says 'woof woof'?",
                "hint": "例：A dog!",
                "expected": "A dog!",
            },
            {
                "prompt": "Clever! And what animal says 'meow'?",
                "hint": "例：A cat!",
                "expected": "A cat!",
            },
            {
                "prompt": "Super! Which animal is big and grey with a long trunk?",
                "hint": "例：An elephant!",
                "expected": "An elephant!",
            },
        ],
        "free_prompt": "What is your favourite animal? Let's talk about it!",
    },
    "kids_colours": {
        "id": "kids_colours",
        "version": "kids",
        "title": "颜色与玩具",
        "subtitle": "Colours and toys",
        "icon": "palette",
        "steps": [
            {
                "prompt": "What colour is the sky on a sunny day?",
                "hint": "例：It is blue!",
                "expected": "It is blue!",
            },
            {
                "prompt": "Good! What colour is a banana?",
                "hint": "例：It is yellow!",
                "expected": "It is yellow!",
            },
        ],
        "free_prompt": "Tell me about your favourite toy and its colour!",
    },
}


def list_scenarios(version: str) -> list[dict]:
    out = []
    for s in SCENARIOS.values():
        if s["version"] == version:
            out.append({
                "id": s["id"],
                "title": s["title"],
                "subtitle": s["subtitle"],
                "icon": s["icon"],
                "steps": len(s["steps"]),
            })
    return out


def get_scenario(scenario_id: str) -> dict:
    return SCENARIOS.get(scenario_id, SCENARIOS["adult_meeting"])
