"""
Interactive CLI Call Simulator for LiveKit Voice Agent Backend.
Tests local product troubleshooting, product queries, and order tracking.
"""

import asyncio
from dotenv import load_dotenv
load_dotenv()

# Apply Windows DNS AF_INET fix before any network calls
from utils.dns_fix import apply_dns_fix
apply_dns_fix()

from tools.agent_tools import CustomerSupportTools
from knowledge_base.retriever import retriever
from workflows.escalation import escalation_engine
from utils.ticket_manager import ticket_manager


async def run_simulation():
    print("=" * 70)
    print(" 📞 LIVEKIT VOICE AGENT CLI SIMULATOR (SAN Telephony Integration)")
    print("=" * 70)
    print("Simulating inbound call from SAN Software PBX...")

    # 1. Automatic Ticket Generation at Call Start
    ticket_info = ticket_manager.create_ticket(caller_phone="+919876543210", source="SAN_TELEPHONY_SIP")
    ticket_id = ticket_info["ticket_id"]

    session_data = {
        "ticket_id": ticket_id,
        "caller_phone": "+919876543210",
        "unresolved_turns": 0
    }
    tools = CustomerSupportTools(session_data=session_data)

    print(f"[AASHA]: Namaste! Customer Support mein aapka swagat hai. Aapki Ticket ID {ticket_id} generate ho gayi hai. Main aapki kya sahayata kar sakti hoon?\n")

    while True:
        try:
            user_input = input("[CALLER]: ").strip()
            if not user_input or user_input.lower() in ("exit", "quit"):
                print("\nEnding call simulation. Goodbye!")
                break

            # 2. Evaluate Human Escalation (Rule 1: Angry customer, Rule 2: Unresolved after 2 turns)
            should_esc, trigger_type, esc_reason = escalation_engine.evaluate_escalation(
                user_input,
                unresolved_turns=session_data["unresolved_turns"]
            )

            if should_esc:
                esc_response = await tools.escalate_to_human(esc_reason)
                print(f"[AASHA]: {esc_response}\n")
                print("[!] Call forwarded to SAN Telephony PBX Human Queue. Simulation Ended.\n")
                break

            input_lower = user_input.lower()

            # Tracking query
            if "track" in input_lower or "awb" in input_lower or "order" in input_lower or "status" in input_lower:
                words = user_input.replace("#", "").split()
                target_id = words[-1] if words else "ORDER12345"
                track_res = await tools.track_order_nimbus(target_id)
                print(f"[AASHA]: {track_res}\n")
                session_data["unresolved_turns"] = 0

            # Local KB Troubleshooting & Product Queries
            else:
                kb_res = await tools.query_knowledge_base(user_input)
                print(f"[AASHA]: {kb_res}\n")
                if "No specific policy" in kb_res:
                    session_data["unresolved_turns"] += 1
                else:
                    session_data["unresolved_turns"] = 0

        except KeyboardInterrupt:
            print("\nSimulation interrupted.")
            break


if __name__ == "__main__":
    asyncio.run(run_simulation())


