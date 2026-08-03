"""
SAN Software PBX & LiveKit SIP Trunk Provisioning Script.
Automates LiveKit Inbound/Outbound SIP Trunk creation and Dispatch Rule setup
for SAN Software IP-PBX / Telephony systems.
"""

import os
import json
import argparse
import asyncio
import httpx
import structlog
from typing import Dict, Any
from config import settings

logger = structlog.get_logger(__name__)


def load_sip_config(config_path: str = "sip_config.json") -> Dict[str, Any]:
    if os.path.exists(config_path):
        with open(config_path, "r", encoding="utf-8") as f:
            return json.load(f)
    return {}


def generate_san_pbx_dialplan(config: Dict[str, Any]) -> str:
    san_cfg = config.get("san_software", {})
    lk_sip_domain = settings.LIVEKIT_SIP_URI.replace("wss://", "").replace("https://", "").split("/")[0]

    username = san_cfg.get("auth_username", settings.SAN_SIP_USERNAME)
    secret = san_cfg.get("auth_password", settings.SAN_SIP_PASSWORD)
    phone = san_cfg.get("phone_numbers", [settings.SAN_SIP_PHONE_NUMBER])[0]

    dialplan = f"""
================================================================================
          SAN SOFTWARE IP-PBX / TELEPHONY SIP TRUNK CONFIGURATION
================================================================================

1. SAN PBX PEER CONFIGURATION (sip.conf or SAN PBX Admin Web Console):
--------------------------------------------------------------------------------
[livekit-sip-trunk]
type=peer
host={lk_sip_domain}
port=5060
transport=udp
defaultuser={username}
secret={secret}
fromuser={phone}
fromdomain={lk_sip_domain}
context=from-san-telephony
insecure=port,invite
disallow=all
allow=ulaw,alaw,opus
directmedia=no

2. SAN PBX OUTBOUND DIALPLAN / ROUTING RULE:
--------------------------------------------------------------------------------
[from-san-telephony]
exten => _X.,1,NoOp(Routing Call from SAN PBX to LiveKit AI Customer Support Agent)
exten => _X.,n,Set(CALLERID(num)={phone})
exten => _X.,n,Dial(SIP/livekit-sip-trunk/${{EXTEN}},60)
exten => _X.,n,Hangup()

3. INBOUND DID SETUP (INCOMING CALLS FROM SAN TELEPHONY TO LIVEKIT):
--------------------------------------------------------------------------------
- Inward DID Number: {phone}
- SIP Target URI: sip:{phone}@{lk_sip_domain}:5060
- Audio Codec: G.711u (ulaw) or G.711a (alaw) / Opus
- LiveKit Agent Target: customer-support-658
================================================================================
"""
    return dialplan


async def setup_livekit_sip_trunks(config: Dict[str, Any]):
    """
    Programmatically creates or prints LiveKit SIP Trunk configuration payloads.
    """
    san_cfg = config.get("san_software", {})
    lk_cfg = config.get("livekit_sip", {})

    logger.info("san_sip_trunk_setup_starting", provider=san_cfg.get("provider_name"))
    print("\n[+] Setting up SAN Software SIP Trunk on LiveKit Cloud/Server...")

    inbound = lk_cfg.get("inbound_trunk", {})
    outbound = lk_cfg.get("outbound_trunk", {})
    dispatch = lk_cfg.get("dispatch_rule", {})

    print(f"\n1. LiveKit Inbound SIP Trunk Payload:")
    print(json.dumps({
        "name": inbound.get("name", "SAN-Software-Inbound-Trunk"),
        "numbers": inbound.get("numbers", [settings.SAN_SIP_PHONE_NUMBER]),
        "auth_username": inbound.get("auth_username", settings.SAN_SIP_USERNAME),
        "auth_password": inbound.get("auth_password", settings.SAN_SIP_PASSWORD)
    }, indent=2))

    print(f"\n2. LiveKit Outbound SIP Trunk Payload:")
    print(json.dumps({
        "name": outbound.get("name", "SAN-Software-Outbound-Trunk"),
        "address": f"{settings.SAN_SIP_SERVER_HOST}:{settings.SAN_SIP_SERVER_PORT}",
        "numbers": outbound.get("numbers", [settings.SAN_SIP_PHONE_NUMBER]),
        "auth_username": outbound.get("auth_username", settings.SAN_SIP_USERNAME),
        "auth_password": outbound.get("auth_password", settings.SAN_SIP_PASSWORD)
    }, indent=2))

    print(f"\n3. LiveKit SIP Dispatch Rule Payload:")
    print(json.dumps({
        "name": dispatch.get("name", "SAN-Software-To-LiveKit-Agent"),
        "rule": {
            "dispatch_individual": {
                "room_prefix": dispatch.get("room_prefix", "sip-call-")
            }
        },
        "room_config": {
            "agent_name": dispatch.get("agent_name", "customer-support-658")
        }
    }, indent=2))

    print("\n[+] SAN Software SIP Trunk configuration compiled successfully.")
    print("\n[+] LiveKit CLI Commands to apply configuration:")
    print(f"    lk sip inbound create sip_config.json")
    print(f"    lk sip outbound create sip_config.json")
    print(f"    lk sip dispatch create sip_config.json")


def main():
    parser = argparse.ArgumentParser(description="SAN Software PBX LiveKit SIP Trunk Setup")
    parser.add_argument("--config", default="sip_config.json", help="Path to SIP JSON config file")
    parser.add_argument("--dialplan", action="store_true", help="Generate SAN PBX Asterisk/SIP Dialplan")
    args = parser.parse_args()

    config = load_sip_config(args.config)

    if args.dialplan:
        print(generate_san_pbx_dialplan(config))
    else:
        asyncio.run(setup_livekit_sip_trunks(config))
        print(generate_san_pbx_dialplan(config))


if __name__ == "__main__":
    main()
