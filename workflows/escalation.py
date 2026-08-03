"""
Human Escalation & SIP Call Forwarding Engine.
Evaluates call sentiment and resolution state to trigger human agent transfer via SAN PBX.

Escalation Triggers:
1. Angry / Frustrated Customer (Abusive, angry, or complaint sentiment)
2. Query Not Understood / Unresolved Query (LLM/KB failure after 2-3 turns)
"""

import structlog
from typing import Dict, Any, Tuple

logger = structlog.get_logger(__name__)

# Trigger 1: Angry/Frustrated Customer & Complaint keywords (Hindi & English)
ANGRY_CUSTOMER_KEYWORDS = [
    "angry", "frustrated", "gussa", "gusse", "bakwas", "bakwaas", "rubbish", "worst",
    "bekar", "fraud", "scam", "cheated", "chor", "dhokha", "terrible", "useless", "pagal",
    "stupid", "idiot", "nonsense", "bad service", "consumer court", "legal action", "fake",
    "register complaint", "complaint", "refund money", "legal matter"
]

# Safety Hazard Keywords (CRITICAL IMMEDIATE ESCALATION)
SAFETY_HAZARD_KEYWORDS = [
    "battery swelling", "swollen battery", "overheating", "heating up", "extremely hot",
    "burning smell", "smoke", "smoke coming out", "electric shock", "current lagna", "dhua", "jal raha"
]

# General Human Request keywords
HUMAN_REQUEST_KEYWORDS = [
    "human agent", "talk to human", "representative", "agent se baat", "human se baat",
    "senior manager", "supervisor", "call transfer", "connect to agent", "support executive"
]


class EscalationEngine:
    def evaluate_escalation(
        self,
        caller_text: str,
        unresolved_turns: int = 0,
        max_turns: int = 3
    ) -> Tuple[bool, str, str]:
        """
        Evaluates caller text and turn state against the System Prompt Escalation Rules.
        Returns: (should_escalate: bool, trigger_type: str, reason: str)
        trigger_types: 'SAFETY_HAZARD', 'ANGRY_CUSTOMER', 'EXPLICIT_REQUEST', 'UNRESOLVED_QUERY', ''
        """
        text_lower = caller_text.lower()

        # Rule 1: CRITICAL Safety Hazard (Battery swelling, overheating, smoke, shock)
        for kw in SAFETY_HAZARD_KEYWORDS:
            if kw in text_lower:
                logger.warning("escalation_safety_hazard_detected", keyword=kw)
                return True, "SAFETY_HAZARD", f"CRITICAL SAFETY CONCERN DETECTED: '{kw}'. Immediate product shutdown and escalation required."

        # Rule 2: Angry / Frustrated Customer Sentiment or Complaint
        for kw in ANGRY_CUSTOMER_KEYWORDS:
            if kw in text_lower:
                logger.info("escalation_angry_customer_detected", keyword=kw)
                return True, "ANGRY_CUSTOMER", f"Angry customer sentiment or complaint registered (Keyword: '{kw}')."

        # Rule 3: Explicit request for human agent
        for kw in HUMAN_REQUEST_KEYWORDS:
            if kw in text_lower:
                logger.info("escalation_human_request_detected", keyword=kw)
                return True, "EXPLICIT_REQUEST", f"Caller explicitly requested human agent (Keyword: '{kw}')."

        # Rule 4: Troubleshooting failed after 3 meaningful attempts
        if unresolved_turns >= max_turns:
            logger.info("escalation_max_turns_reached", turns=unresolved_turns)
            return True, "UNRESOLVED_QUERY", f"Troubleshooting failed after {unresolved_turns} attempts."

        return False, "", ""

    def generate_handoff_message(self, trigger_type: str = "UNRESOLVED_QUERY", language: str = "hi") -> str:
        """
        Generates empathetic spoken message before call transfer to SAN Telephony PBX human queue.
        """
        if trigger_type == "SAFETY_HAZARD":
            if language.startswith("hi"):
                return (
                    "Kripya suraksha ke liye product ka istemal turant band kar dein. "
                    "Main aapki call hamare senior safety specialist ko immediately transfer kar rahi hoon. Line par bane rahein."
                )
            return (
                "For your safety, please stop using the product immediately. "
                "I am transferring your call to our senior technical specialist right away. Please hold."
            )
        elif trigger_type == "ANGRY_CUSTOMER":
            if language.startswith("hi"):
                return (
                    "Main aapki pareshani samajh sakti hoon. Aapki samasya ko solve karne ke liye main call senior executive ko transfer kar rahi hoon. "
                    "Kripya line par bane rahein."
                )
            return (
                "I sincerely apologize for the experience. I am connecting you directly to a senior support manager. Please stay on the line."
            )
        else:
            if language.startswith("hi"):
                return (
                    "Main aapki call hamare customer support specialist ko transfer kar rahi hoon jo aage aapki sahayata karenge. "
                    "Kripya line par bane rahein."
                )
            return (
                "I am transferring your call to a customer support specialist who will assist you further. Please stay on the line."
            )

    def get_san_pbx_transfer_extension(self, trigger_type: str) -> str:
        """
        Returns target SAN Software PBX extension or queue for call transfer.
        """
        if trigger_type in ("SAFETY_HAZARD", "ANGRY_CUSTOMER"):
            return "8002"  # Priority Senior Supervisor / Safety Queue in SAN PBX
        return "8001"      # General Customer Support Agent Queue in SAN PBX


escalation_engine = EscalationEngine()

