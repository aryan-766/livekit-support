"""
Windows DNS Fix for Python asyncio / httpx.
On some Windows machines, socket.getaddrinfo() with no address-family hint
fails for certain domains (e.g., *.zoho.in) even though AF_INET resolves fine.

Apply this module at startup to patch asyncio's default resolver so that
IPv4 lookup is always attempted first.
"""

import asyncio
import socket
import logging

logger = logging.getLogger(__name__)

_original_getaddrinfo = socket.getaddrinfo


def _patched_getaddrinfo(host, port, family=0, type=0, proto=0, flags=0):
    """
    Patched getaddrinfo: if the default resolution fails and no family was
    specified, retry explicitly with AF_INET (IPv4).
    """
    try:
        return _original_getaddrinfo(host, port, family, type, proto, flags)
    except OSError:
        if family == 0:
            try:
                result = _original_getaddrinfo(host, port, socket.AF_INET, type, proto, flags)
                logger.debug("dns_fix: AF_INET fallback succeeded for %s", host)
                return result
            except OSError:
                pass
        raise


def apply_dns_fix():
    """
    Call this once at application startup to enable the DNS fix.
    Safe to call multiple times — won't double-patch.
    """
    if socket.getaddrinfo is not _patched_getaddrinfo:
        socket.getaddrinfo = _patched_getaddrinfo
        logger.info("dns_fix: Windows AF_INET fallback patch applied")
