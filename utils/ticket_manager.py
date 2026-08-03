"""
Automatic Support Ticket Manager & Call Logger.
Generates unique Ticket IDs, logs conversation turns, tracks resolution status,
and saves ticket history locally for audit and CRM sync.
"""

import json
import os
import time
import uuid
import structlog
from datetime import datetime
from typing import Dict, Any, Optional

logger = structlog.get_logger(__name__)

TICKETS_FILE = "tickets_log.json"


class SupportTicketManager:
    def __init__(self, tickets_filepath: str = TICKETS_FILE):
        self.filepath = tickets_filepath
        self._ensure_file_exists()

    def _ensure_file_exists(self):
        if not os.path.exists(self.filepath):
            with open(self.filepath, "w", encoding="utf-8") as f:
                json.dump({}, f, indent=2)

    def create_ticket(
        self,
        caller_phone: Optional[str] = None,
        source: str = "SAN_TELEPHONY_SIP"
    ) -> Dict[str, Any]:
        """
        Generates an automatic Support Ticket at the start of every call.
        """
        date_str = datetime.now().strftime("%Y%m%d")
        random_suffix = str(uuid.uuid4().hex[:4]).upper()
        ticket_id = f"TKT-{date_str}-{random_suffix}"

        ticket_data = {
            "ticket_id": ticket_id,
            "created_at": datetime.now().isoformat(),
            "source": source,
            "caller_phone": caller_phone or "Unknown SIP Caller",
            "status": "OPEN",  # OPEN, RESOLVED, ESCALATED_HUMAN
            "intent": None,
            "transcript_turns": [],
            "tools_called": [],
            "escalation_reason": None,
            "resolution_notes": None
        }

        try:
            with open(self.filepath, "r+", encoding="utf-8") as f:
                data = json.load(f)
                data[ticket_id] = ticket_data
                f.seek(0)
                json.dump(data, f, indent=2)
                f.truncate()
        except Exception as e:
            logger.error("ticket_creation_failed", error=str(e))

        logger.info("ticket_created", ticket_id=ticket_id, phone=caller_phone)
        return ticket_data

    def update_ticket(
        self,
        ticket_id: str,
        status: Optional[str] = None,
        intent: Optional[str] = None,
        turn_text: Optional[str] = None,
        tool_used: Optional[str] = None,
        escalation_reason: Optional[str] = None,
        notes: Optional[str] = None
    ):
        """
        Updates an existing ticket with conversation progress, tools called, or escalation status.
        """
        if not ticket_id or not os.path.exists(self.filepath):
            return

        try:
            with open(self.filepath, "r+", encoding="utf-8") as f:
                data = json.load(f)
                if ticket_id in data:
                    t_data = data[ticket_id]
                    if status:
                        t_data["status"] = status
                    if intent:
                        t_data["intent"] = intent
                    if turn_text:
                        t_data["transcript_turns"].append(turn_text)
                    if tool_used and tool_used not in t_data["tools_called"]:
                        t_data["tools_called"].append(tool_used)
                    if escalation_reason:
                        t_data["escalation_reason"] = escalation_reason
                    if notes:
                        t_data["resolution_notes"] = notes

                    f.seek(0)
                    json.dump(data, f, indent=2)
                    f.truncate()
                    logger.info("ticket_updated", ticket_id=ticket_id, status=t_data["status"])
        except Exception as e:
            logger.error("ticket_update_failed", ticket_id=ticket_id, error=str(e))


ticket_manager = SupportTicketManager()
