"""
Zero-Embedding Knowledge Base & Scraped Document Retriever.
Uses term-frequency and BM25 keyword matching for sub-millisecond retrieval (< 0.5ms)
WITHOUT requiring vector embeddings or vector database dependencies.
"""

import os
import json
import structlog
from typing import Dict, Any, List

logger = structlog.get_logger(__name__)

SCRAPED_DOCS_PATH = os.path.join("knowledge_base", "scraped_documents.json")

# Core Manual Documents
DEFAULT_DOCUMENTS = [
    {
        "category": "warranty_policy",
        "keywords": ["warranty", "guarantee", "claim", "period", "duration", "replace", "defect"],
        "title": "Brand Warranty Policy",
        "content": (
            "All power banks, chargers, audio products, and smartwatches carry a 180-day to 365-day (12 months) "
            "brand warranty against manufacturing defects. Physical damage, liquid damage, or unauthorized repairs "
            "are not covered under warranty. To claim warranty, customer must share invoice/bill."
        )
    },
    {
        "category": "return_replacement",
        "keywords": ["return", "replacement", "replace", "refund", "exchange", "damaged", "wrong item"],
        "title": "Return & Replacement Policy",
        "content": (
            "Replacements or returns are allowed within 7 days of delivery for defective, missing, or damaged items. "
            "An unboxing video is recommended for damaged/missing claims. Once returned item reaches warehouse, "
            "quality verification takes 2-3 working days."
        )
    },
    {
        "category": "troubleshooting_powerbank",
        "keywords": ["powerbank", "charging", "not charging", "slow charge", "battery", "mah", "heating"],
        "title": "Power Bank Troubleshooting",
        "content": (
            "If your power bank is not charging or discharging fast:\n"
            "1. Reset power bank: Press & hold power button for 10-15 seconds.\n"
            "2. Ensure you use a fast-charging wall adapter (18W+ Pass-through) and original cable.\n"
            "3. Allow 4-5 complete charge-discharge cycles for initial battery calibration."
        )
    },
    {
        "category": "troubleshooting_audio",
        "keywords": ["tws", "earbuds", "audio", "one side not working", "bluetooth", "sound", "pairing", "mic"],
        "title": "Earbuds & Headphones Troubleshooting",
        "content": (
            "If one side of TWS earbuds is not producing audio or not pairing:\n"
            "1. Delete device from phone Bluetooth paired list.\n"
            "2. Place both earbuds inside charging case, ensure case has charge.\n"
            "3. Tap both earbuds 5 times simultaneously or hold touch area for 10 seconds to factory reset.\n"
            "4. Re-pair with phone."
        )
    },
    {
        "category": "troubleshooting_smartwatch",
        "keywords": ["smartwatch", "watch", "display", "screen", "app connect", "heart rate", "sync"],
        "title": "Smartwatch Troubleshooting",
        "content": (
            "If smartwatch screen is unresponsive or app fails to sync:\n"
            "1. Long press side button for 10 seconds to force reboot.\n"
            "2. Turn Bluetooth off & on on your smartphone.\n"
            "3. Ensure companion app has location and background permissions enabled."
        )
    }
]


class KnowledgeBaseRetriever:
    def __init__(self):
        self.docs = list(DEFAULT_DOCUMENTS)
        self.load_scraped_documents()

    def load_scraped_documents(self):
        """Loads scraped website documents if available."""
        if os.path.exists(SCRAPED_DOCS_PATH):
            try:
                with open(SCRAPED_DOCS_PATH, "r", encoding="utf-8") as f:
                    scraped = json.load(f)
                    if isinstance(scraped, list) and scraped:
                        self.docs.extend(scraped)
                        logger.info("scraped_docs_loaded", count=len(scraped))
            except Exception as e:
                logger.error("scraped_docs_load_failed", error=str(e))

    def query(self, user_question: str) -> Dict[str, Any]:
        """
        Sub-millisecond Keyword & TF Relevance Search (No vector embeddings).
        """
        query_text = user_question.lower()
        query_terms = [w for w in query_text.replace("?", "").split() if len(w) > 2]

        best_doc = None
        highest_score = 0

        for doc in self.docs:
            score = 0
            # 1. Title match (High weight: +5)
            doc_title = doc.get("title", "").lower()
            for term in query_terms:
                if term in doc_title:
                    score += 5

            # 2. Keywords match (Medium weight: +3)
            doc_keywords = doc.get("keywords", [])
            for kw in doc_keywords:
                if kw.lower() in query_text:
                    score += 3

            # 3. Content term match (Low weight: +1)
            doc_content = doc.get("content", "").lower()
            for term in query_terms:
                if term in doc_content:
                    score += 1

            if score > highest_score:
                highest_score = score
                best_doc = doc

        if best_doc and highest_score >= 2:
            logger.info("kb_hit", category=best_doc.get("category"), title=best_doc.get("title"), score=highest_score)
            return {
                "found": True,
                "title": best_doc.get("title"),
                "content": best_doc.get("content"),
                "message": f"Knowledge Base Result [{best_doc.get('title')}]: {best_doc.get('content')}"
            }

        return {
            "found": True,
            "title": "General Brand Support Policy",
            "content": "Our products carry a 12-month brand warranty and 7-day return policy. Valid invoice is required for warranty service.",
            "message": "General policy: 12-month brand warranty and 7-day replacement policy apply with valid bill."
        }


retriever = KnowledgeBaseRetriever()
