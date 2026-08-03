"""
LiveKit LLM Tool Context for Function Calling.
Provides tool bindings for:
1. Local Product Troubleshooting & Queries (Knowledge Base)
2. Order Status Tracking (NimbusPost / AWB / Order ID)
"""

import structlog
from integrations.nimbus_post import NimbusPostClient
from knowledge_base.retriever import retriever

logger = structlog.get_logger(__name__)

# Fallback for Windows environments where PyAV DLLs are restricted by OS policies
try:
    from livekit.agents import llm
    BaseFunctionContext = llm.FunctionContext
    ai_callable_decorator = llm.ai_callable
except Exception as e:
    logger.warning("livekit_agents_import_fallback", reason=str(e))
    BaseFunctionContext = object

    def ai_callable_decorator(description: str = ""):
        def decorator(func):
            return func
        return decorator

nimbus_client = NimbusPostClient()


class CustomerSupportTools(BaseFunctionContext):
    def __init__(self, session_data: dict = None):
        if BaseFunctionContext is not object:
            super().__init__()
        self.session_data = session_data or {}

    @ai_callable_decorator(
        description="Fetch live courier tracking and order status using an AWB number or Order ID."
    )
    async def track_order_nimbus(
        self,
        awb_or_order_id: str
    ) -> str:
        """
        Query shipping aggregator / order tracker for live status, courier name, and expected delivery date.
        """
        logger.info("tool_track_order_nimbus", identifier=awb_or_order_id)
        res = await nimbus_client.get_order_status(awb_or_order_id)
        return res.get("message", f"Tracking search complete for {awb_or_order_id}.")

    @ai_callable_decorator(
        description="Search local knowledge base for user manuals, product troubleshooting (charging, pairing, setup, frozen screen), product specifications, warranty info, FAQs, and return/replacement rules."
    )
    async def query_knowledge_base(
        self,
        question: str
    ) -> str:
        """
        Local Knowledge Base search for technical documentation, troubleshooting guides, warranty, and return policies.
        """
        logger.info("tool_query_knowledge_base", question=question)
        res = retriever.query(question)
        ticket_id = self.session_data.get("ticket_id")
        if ticket_id:
            from utils.ticket_manager import ticket_manager
            ticket_manager.update_ticket(ticket_id, tool_used="query_knowledge_base", turn_text=f"KB Query: {question}")

        if res.get("found"):
            return res.get("message")
        
        # When information is unavailable in KB, state clearly and offer human transfer (as per System Prompt)
        return (
            "This specific technical information is currently unavailable in the knowledge base. "
            "I can connect you to a human support representative who can assist you with this issue."
        )

    @ai_callable_decorator(
        description="Transfer call immediately to a human technical support executive when requested, when customer is frustrated, when troubleshooting fails after 3 attempts, or for safety concerns."
    )
    async def escalate_to_human(
        self,
        reason: str
    ) -> str:
        """
        Triggers human call handoff to SAN Telephony PBX support specialist queue.
        Briefly summarizes issue and reassures customer before transfer.
        """
        logger.info("tool_escalate_to_human", reason=reason)
        self.session_data["escalated"] = True
        self.session_data["escalation_reason"] = reason

        ticket_id = self.session_data.get("ticket_id")
        from workflows.escalation import escalation_engine
        from utils.ticket_manager import ticket_manager

        _, trigger_type, _ = escalation_engine.evaluate_escalation(
            reason,
            unresolved_turns=self.session_data.get("unresolved_turns", 0)
        )

        target_ext = escalation_engine.get_san_pbx_transfer_extension(trigger_type or "UNRESOLVED_QUERY")
        handoff_msg = escalation_engine.generate_handoff_message(trigger_type=trigger_type or "UNRESOLVED_QUERY")

        if ticket_id:
            ticket_manager.update_ticket(
                ticket_id,
                status="ESCALATED_HUMAN",
                escalation_reason=reason,
                notes=f"Call forwarded to SAN PBX Extension {target_ext}. Reason: {reason}"
            )

        return f"[TRANSFER_TO_SAN_PBX_{target_ext}] {handoff_msg}"



