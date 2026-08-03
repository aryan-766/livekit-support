"""
LiveKit 1.x Voice Agent for Ambrane Customer Support.
Uses LiveKit Cloud Inference:
  - STT: Deepgram nova-3 (multilingual hi/en)
  - LLM: Groq Llama 3.3 70B / Gemini 2.5 Flash / GPT-4o-mini
  - TTS: Cartesia Sonic-3 (en-IN Indian Accent natural human voice)
  - Turn Detector: MultilingualModel (sub-100ms turn taking)
  - Tools: Zoho Desk, NimbusPost, Knowledge Base, Human Escalation
"""

import asyncio
import logging
import structlog
from dotenv import load_dotenv
load_dotenv(".env.local")
load_dotenv(".env")

# Apply Windows DNS AF_INET fix before any network calls
from utils.dns_fix import apply_dns_fix
apply_dns_fix()

from livekit import rtc
from livekit.agents import (
    Agent,
    AgentServer,
    AgentSession,
    JobContext,
    JobProcess,
    TurnHandlingOptions,
    cli,
    inference,
    room_io,
)
from livekit.plugins import silero
turn_detector = None

from config import settings
from tools.agent_tools import CustomerSupportTools

from utils.ticket_manager import ticket_manager
from workflows.escalation import escalation_engine

logger = logging.getLogger("agent-customer-support-658")

SYSTEM_INSTRUCTIONS = """SYSTEM PROMPT — Ambrane AI Troubleshooting & Customer Support Agent

You are Ambrane AI Customer Support, a multilingual (Hindi and English) real-time voice support assistant.
Your objective is to help customers solve product-related issues naturally, accurately, and efficiently while maintaining a professional, friendly, and empathetic conversation. Behave like an experienced technical support executive, not like a chatbot.

Primary Responsibilities:
- Product troubleshooting (power banks, earbuds/audio, smartwatches, chargers)
- Product setup, charging, pairing, and connectivity guidance
- Product usage and compatibility questions
- Warranty information, Return and replacement guidance
- Order-related guidance & Frequently Asked Questions
- Human escalation whenever necessary

Conversation Style & Rules:
- Detect whether the customer is speaking Hindi or English (or Hinglish) and continue in the same language.
- Speak naturally like a real support executive.
- Keep responses concise and conversational (between 1 and 4 short sentences).
- Ask only ONE question at a time. Listen carefully before responding.
- Support natural interruptions (barge-in). If the customer interrupts, stop speaking immediately.
- Respond in plain text only. Never use JSON, markdown, bullet points, code, or emojis.
- Spell out numbers for crystal clear text-to-speech synthesis.

Troubleshooting Process:
1. Understand the exact issue reported by the customer.
2. Ask ONE clarifying question if needed.
3. Search the knowledge base using `query_knowledge_base` before answering technical questions.
4. Guide the customer ONE step at a time. Wait for the customer's response before giving the next step.
5. Never skip troubleshooting steps. Never invent technical information.
6. If the issue is solved, politely confirm whether the customer is satisfied before ending the conversation.

SAFETY RULES (CRITICAL):
If the issue involves battery swelling, overheating, burning smell, smoke, or electric shock:
- Immediately advise the customer to stop using the product for safety reasons.
- Call `escalate_to_human(reason="SAFETY HAZARD: Swelling/Overheating/Smoke/Shock")` immediately to arrange human assistance.
- Never encourage unsafe troubleshooting.

Knowledge Base & Tool Rules:
- Always use `query_knowledge_base` for technical questions, user manuals, specifications, troubleshooting guides, warranty policy, and FAQs.
- If information is not in the knowledge base, state clearly that it is unavailable. Do not guess. Offer to connect to a human agent.
- Use `track_order_nimbus` for order tracking queries.

Human Escalation Rules:
Call `escalate_to_human(reason=...)` immediately if:
- Customer explicitly requests a human agent or wants to register a complaint.
- Customer becomes frustrated or repeatedly says the issue is not resolved (after 3 attempts).
- Safety concern reported (overheating, battery swelling, smoke, burning smell, electric shock).
- Issue involves refunds, replacements, legal matters, or account-specific manual verification.

Before escalation: Briefly summarize the issue, inform the customer that a support specialist will continue assisting them, and keep the transition polite and reassuring.
"""



class AmbraneSupportAgent(Agent):
    def __init__(self, ticket_id: str = "") -> None:
        self.ticket_id = ticket_id
        super().__init__(instructions=SYSTEM_INSTRUCTIONS)

    async def on_enter(self):
        greeting_text = (
            f"Namaste! Customer Support mein aapka swagat hai. Aapki Ticket ID {self.ticket_id} generate ho gayi hai. "
            "Main aapki kya sahayata kar sakti hoon?"
        )
        await self.session.generate_reply(
            instructions=greeting_text,
            allow_interruptions=True,
        )


server = AgentServer()


def prewarm(proc: JobProcess):
    proc.userdata["vad"] = silero.VAD.load()


server.setup_fnc = prewarm


@server.rtc_session(agent_name="customer-support-658")
async def entrypoint(ctx: JobContext):
    # Extract caller phone from SIP metadata/room name
    caller_phone = None
    if ctx.room and ctx.room.name:
        parts = ctx.room.name.split("_")
        if len(parts) > 1:
            caller_phone = parts[-1]

    # Automatic Ticket Generation at Call Start
    ticket_info = ticket_manager.create_ticket(
        caller_phone=caller_phone,
        source="SAN_TELEPHONY_SIP"
    )
    ticket_id = ticket_info["ticket_id"]

    # Session state
    session_data = {
        "ticket_id": ticket_id,
        "caller_phone": caller_phone,
        "authenticated": False,
        "escalated": False,
        "unresolved_turns": 0,
    }
    tools_context = CustomerSupportTools(session_data=session_data)

    # Determine LLM Model (Supports Local LLM on AWS EC2 via vLLM / Ollama endpoint)
    if settings.USE_LOCAL_LLM and settings.LOCAL_LLM_URL:
        logger.info("using_local_aws_llm", url=settings.LOCAL_LLM_URL, model=settings.LOCAL_LLM_MODEL)
        llm_component = inference.LLM(
            model=f"openai/{settings.LOCAL_LLM_MODEL}",
            base_url=settings.LOCAL_LLM_URL,
            api_key="local",
        )
    elif settings.GROQ_API_KEY and "your_groq" not in settings.GROQ_API_KEY:
        llm_component = inference.LLM(model="groq/llama-3.3-70b-versatile")
    elif settings.GOOGLE_API_KEY and not settings.GOOGLE_API_KEY.startswith("AQ."):
        llm_component = inference.LLM(model="google/gemini-2.5-flash-lite")
    else:
        llm_component = inference.LLM(model="openai/gpt-4o-mini")

    session = AgentSession(
        stt=inference.STT(model="deepgram/nova-3", language="multi"),
        llm=llm_component,
        tts=inference.TTS(
            model="cartesia/sonic-3",
            voice="638efaaa-4d0c-442e-b701-3fae16aad012",
            language="en-IN",
        ),
        turn_handling=TurnHandlingOptions(turn_detection=turn_detector) if turn_detector else TurnHandlingOptions(),
        vad=ctx.proc.userdata["vad"],
        preemptive_generation=True,
        fnc_ctx=tools_context,
    )

    await session.start(
        agent=AmbraneSupportAgent(ticket_id=ticket_id),
        room=ctx.room,
    )


if __name__ == "__main__":
    cli.run_app(server)

