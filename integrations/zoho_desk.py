"""
Zoho Desk CRM Async API Client.
Handles OAuth2 token refresh, ticket lookups by number, contact search, ticket creation and updates.
"""

import httpx
import structlog
import time
from typing import Optional, Dict, Any, List
from config import settings

logger = structlog.get_logger(__name__)

# Ambrane India Pvt. Ltd — default Zoho Desk department
ZOHO_DEPARTMENT_ID = "235943000000010772"

# Token cache
_zoho_token: Optional[str] = None
_token_fetched_at: float = 0.0
TOKEN_TTL: int = 3500  # ~1 hour, Zoho access tokens expire in 3600s


class ZohoDeskClient:
    def __init__(self):
        self.base_url = settings.ZOHO_DESK_URL
        self.org_id = settings.ZOHO_ORG_ID

    @property
    def is_configured(self) -> bool:
        return bool(
            settings.ZOHO_CLIENT_ID
            and "your_zoho" not in settings.ZOHO_CLIENT_ID.lower()
            and settings.ZOHO_REFRESH_TOKEN
        )

    async def _get_token(self) -> Optional[str]:
        """Fetch OAuth2 access token using refresh token, with TTL-based caching."""
        global _zoho_token, _token_fetched_at
        now = time.time()
        if _zoho_token and (now - _token_fetched_at < TOKEN_TTL):
            return _zoho_token

        if not self.is_configured:
            return None

        try:
            async with httpx.AsyncClient(timeout=10.0) as client:
                resp = await client.post(
                    "https://accounts.zoho.in/oauth/v2/token",
                    params={
                        "refresh_token": settings.ZOHO_REFRESH_TOKEN,
                        "client_id": settings.ZOHO_CLIENT_ID,
                        "client_secret": settings.ZOHO_CLIENT_SECRET,
                        "grant_type": "refresh_token",
                    },
                )
                resp.raise_for_status()
                _zoho_token = resp.json()["access_token"]
                _token_fetched_at = now
                logger.info("zoho_token_refreshed")
                return _zoho_token
        except Exception as e:
            logger.error("zoho_oauth_token_error", error=str(e))
            _zoho_token = None
            return None

    def _headers(self, token: str) -> Dict[str, str]:
        return {
            "Authorization": f"Zoho-oauthtoken {token}",
            "orgId": self.org_id,
        }

    async def get_ticket_by_number(self, ticket_number: str) -> Dict[str, Any]:
        """
        Fetch a specific Zoho Desk ticket by its human readable ticket number (e.g. 1024 / T-1024).
        """
        if not self.is_configured:
            logger.info("zoho_mock_ticket_lookup", ticket_number=ticket_number)
            return {
                "found": True,
                "ticket_number": str(ticket_number),
                "subject": f"Mock Support Request #{ticket_number}",
                "status": "Open",
                "customer_name": "Demo Customer",
                "email": "customer@example.com",
                "created_time": "2026-07-24",
                "description": "Order tracking and warranty query.",
                "message": f"Mock Zoho ticket status for ticket #{ticket_number} (Zoho credentials not configured)."
            }

        clean_target = str(ticket_number).strip().replace("#", "").replace("T-", "")
        token = await self._get_token()
        if not token:
            return {"found": False, "error": "Could not authenticate with Zoho Desk."}

        try:
            async with httpx.AsyncClient(timeout=8.0) as client:
                resp = await client.get(
                    f"{self.base_url}/tickets",
                    headers=self._headers(token),
                    params={"limit": 50},
                )
                if resp.status_code == 200:
                    tickets = resp.json().get("data", [])
                    for t in tickets:
                        num_str = str(t.get("ticketNumber", "")).strip()
                        if num_str == clean_target or clean_target in num_str:
                            return {
                                "found": True,
                                "ticket_id": t.get("id"),
                                "ticket_number": t.get("ticketNumber"),
                                "subject": t.get("subject"),
                                "status": t.get("status"),
                                "email": t.get("email"),
                                "phone": t.get("phone"),
                                "created_time": t.get("createdTime"),
                                "description": t.get("description") or "Active support ticket.",
                                "message": f"Zoho Ticket #{t.get('ticketNumber')} status is '{t.get('status')}'."
                            }

            return {
                "found": False,
                "message": f"No ticket found with number #{ticket_number} in Zoho Desk."
            }

        except Exception as e:
            logger.error("zoho_get_ticket_error", error=str(e))
            return {"found": False, "error": "Unable to connect to Zoho Desk API."}

    async def find_contact_by_phone(self, phone: str) -> Dict[str, Any]:
        """Search contacts by phone number using the /contacts API."""
        if not self.is_configured:
            return {
                "found": True,
                "contact_id": "MOCK-CONTACT-101",
                "name": "Valued Customer",
                "phone": phone
            }

        token = await self._get_token()
        if not token:
            return {"found": False}

        phone_digits = "".join(c for c in phone if c.isdigit())
        try:
            async with httpx.AsyncClient(timeout=8.0) as client:
                # Search contacts endpoint with phone
                resp = await client.get(
                    f"{self.base_url}/contacts/search",
                    headers=self._headers(token),
                    params={"limit": 10, "searchStr": phone_digits},
                )
                if resp.status_code == 200:
                    contacts = resp.json().get("data", [])
                    for c in contacts:
                        c_phone = "".join(x for x in (c.get("phone") or c.get("mobile") or "") if x.isdigit())
                        if c_phone and (c_phone == phone_digits or phone_digits in c_phone):
                            return {
                                "found": True,
                                "contact_id": c.get("id"),
                                "name": f"{c.get('firstName', '')} {c.get('lastName', '')}".strip(),
                                "email": c.get("email"),
                                "phone": phone
                            }

                # Fallback: search recent tickets by phone
                resp2 = await client.get(
                    f"{self.base_url}/tickets",
                    headers=self._headers(token),
                    params={"limit": 50},
                )
                if resp2.status_code == 200:
                    tickets = resp2.json().get("data", [])
                    for t in tickets:
                        t_phone = "".join(x for x in (t.get("phone") or "") if x.isdigit())
                        if t_phone and t_phone == phone_digits:
                            return {
                                "found": True,
                                "contact_id": t.get("contactId"),
                                "email": t.get("email"),
                                "phone": phone,
                                "ticket_number": t.get("ticketNumber")
                            }
        except Exception as e:
            logger.error("zoho_find_contact_error", error=str(e))

        return {"found": False}

    # Pre-created fallback contact for agent-generated tickets
    _FALLBACK_CONTACT_ID = "235943000020318274"  # Voice Agent Test contact

    async def _get_or_create_contact_id(
        self,
        client: httpx.AsyncClient,
        token: str,
        phone: Optional[str],
        email: Optional[str]
    ) -> str:
        """Find existing contact or create a new one, returning contactId."""
        # Search by phone
        if phone:
            phone_digits = "".join(c for c in phone if c.isdigit())
            try:
                r = await client.get(
                    f"{self.base_url}/contacts/search",
                    headers=self._headers(token),
                    params={"limit": 5, "searchStr": phone_digits},
                )
                if r.status_code == 200:
                    for c in r.json().get("data", []):
                        return c["id"]
            except Exception:
                pass

        # Create new contact
        try:
            contact_payload = {
                "lastName": "Customer",
                "email": email or f"customer_{phone or 'unknown'}@ambraneindia.in",
            }
            if phone:
                contact_payload["phone"] = phone
            rc = await client.post(
                f"{self.base_url}/contacts",
                headers=self._headers(token),
                json=contact_payload
            )
            if rc.status_code in (200, 201):
                return rc.json()["id"]
        except Exception as e:
            logger.warning("zoho_create_contact_failed", error=str(e))

        return self._FALLBACK_CONTACT_ID

    async def create_ticket(
        self,
        subject: str,
        description: str,
        phone: Optional[str] = None,
        email: Optional[str] = None,
        priority: str = "Medium"
    ) -> Dict[str, Any]:
        """Create a new ticket in Zoho Desk, resolving contactId automatically."""
        if not self.is_configured:
            import random
            mock_num = f"T-{random.randint(1000, 9999)}"
            return {
                "success": True,
                "ticket_id": f"MOCK-{mock_num}",
                "ticket_number": mock_num,
                "message": f"Mock ticket {mock_num} created."
            }

        token = await self._get_token()
        if not token:
            return {"success": False, "error": "Zoho Desk OAuth token unavailable."}

        try:
            async with httpx.AsyncClient(timeout=10.0) as client:
                contact_id = await self._get_or_create_contact_id(client, token, phone, email)
                payload = {
                    "subject": subject,
                    "description": description,
                    "departmentId": ZOHO_DEPARTMENT_ID,
                    "contactId": contact_id,
                    "priority": priority,
                }
                if email:
                    payload["email"] = email
                if phone:
                    payload["phone"] = phone
                resp = await client.post(
                    f"{self.base_url}/tickets",
                    headers=self._headers(token),
                    json=payload
                )
                if resp.status_code in (200, 201):
                    data = resp.json()
                    return {
                        "success": True,
                        "ticket_id": data.get("id"),
                        "ticket_number": data.get("ticketNumber"),
                        "message": f"Ticket #{data.get('ticketNumber')} created successfully."
                    }
                else:
                    logger.error("zoho_create_ticket_http_error", status=resp.status_code, body=resp.text[:300])
        except Exception as e:
            logger.error("zoho_create_ticket_error", error=str(e))

        return {"success": False, "error": "Failed to create ticket in Zoho Desk."}

    async def update_ticket(
        self,
        ticket_id_or_number: str,
        comment: str,
        status: Optional[str] = None
    ) -> Dict[str, Any]:
        """Update ticket status and append notes/comments."""
        if not self.is_configured:
            return {
                "success": True,
                "message": f"Mock ticket #{ticket_id_or_number} updated with comment: '{comment[:30]}...'"
            }

        token = await self._get_token()
        if not token:
            return {"success": False, "error": "Zoho Desk OAuth token unavailable."}

        try:
            # First get internal ID if ticket_number was supplied
            ticket_info = await self.get_ticket_by_number(ticket_id_or_number)
            internal_id = ticket_info.get("ticket_id") or ticket_id_or_number

            async with httpx.AsyncClient(timeout=8.0) as client:
                # Add comment
                if comment:
                    await client.post(
                        f"{self.base_url}/tickets/{internal_id}/comments",
                        headers=self._headers(token),
                        json={"content": comment, "isPublic": False}
                    )

                # Update status if requested
                if status:
                    await client.patch(
                        f"{self.base_url}/tickets/{internal_id}",
                        headers=self._headers(token),
                        json={"status": status}
                    )

                return {
                    "success": True,
                    "message": f"Ticket #{ticket_id_or_number} successfully updated in Zoho Desk."
                }
        except Exception as e:
            logger.error("zoho_update_ticket_error", error=str(e))
            return {"success": False, "error": "Failed to update ticket in Zoho Desk."}
