# SAN Software PBX / Telephony SIP Trunk Setup Guide for LiveKit AI Voice Agent

Iss setup guide mein **SAN Software IP-PBX / SAN Telephony** aur **LiveKit Cloud / SIP Gateway** ke beech SIP Trunk configure karne ke poore steps diye gaye hain.

---

## 1. Features & Scope Summary

Voice Agent sirf **3 core modules** par focused hai:
1. **Local Troubleshooting**:
   - Power bank reset & fast-charging troubleshooting
   - TWS Earbuds / Audio Bluetooth pairing reset & single-side audio fixes
   - Smartwatch sync & display reboot instructions
2. **Product Related Queries**:
   - 12-month brand warranty policies & claim rules
   - 7-day replacement/return policies
   - Product specifications and usage guidelines
3. **Order Status Tracking**:
   - NimbusPost courier live tracking via Order ID or AWB number

---

## 2. SAN Software PBX Integration Architecture

```
[ Customer Phone / DID Call ]
              │
              ▼
   [ SAN Software IP-PBX ]
              │ (SIP Trunk over Port 5060 / G.711 / Opus)
              ▼
    [ LiveKit SIP Gateway ] ── (sip.livekit.cloud)
              │
              ▼ (Dispatch Rule: customer-support-658)
  [ LiveKit Voice Agent (agent.py) ]
    ├─ STT: Deepgram Nova-3 (Hindi / Hinglish)
    ├─ LLM: Groq Llama 3.3 / Gemini 2.5 Flash
    ├─ TTS: Cartesia Sonic-3 (Indian English / Hindi Accent)
    └─ Tools: Local KB + NimbusPost Order Tracking
```

---

## 3. Configuration Steps

### Step 1: SAN PBX SIP Peer Setup
SAN PBX / SAN Dialer Web Admin Panel par naya SIP Trunk / Gateway banayein:

* **Trunk Name**: `LiveKit-AI-Agent`
* **SIP Server Domain**: `sip.livekit.cloud`
* **SIP Port**: `5060` (UDP)
* **Auth Username**: `san_livekit_user`
* **Auth Password**: `SAN_SIP_Secret_Password_123`
* **Outbound Caller ID**: Your DID Number (e.g., `+911145678900`)
* **Supported Audio Codecs**: G.711u (PCMU), G.711a (PCMA), or Opus

### Step 2: LiveKit SIP Trunk & Dispatch Provisioning
Project directory mein provisioning script run karein:

```bash
python san_sip_trunk_setup.py
```

LiveKit CLI se SIP Inbound/Outbound trunks create karne ke liye:

```bash
lk sip inbound create sip_config.json
lk sip outbound create sip_config.json
lk sip dispatch create sip_config.json
```

---

## 4. Environment Variables (`.env`)

```env
# LiveKit Cloud Credentials
LIVEKIT_URL=wss://your-project.livekit.cloud
LIVEKIT_API_KEY=your_api_key
LIVEKIT_API_SECRET=your_api_secret

# SAN Software SIP Trunk Credentials
SAN_SIP_SERVER_HOST=pbx.sansoftware.com
SAN_SIP_SERVER_PORT=5060
SAN_SIP_USERNAME=san_livekit_user
SAN_SIP_PASSWORD=SAN_SIP_Secret_Password_123
SAN_SIP_PHONE_NUMBER=+911145678900
LIVEKIT_SIP_URI=sip.livekit.cloud

# AI Speech & LLM Models
DEEPGRAM_API_KEY=your_deepgram_key
GROQ_API_KEY=your_groq_key
GOOGLE_API_KEY=your_gemini_key
```

---

## 5. Running the Agent

Start the LiveKit worker agent:

```bash
python agent.py dev
```

Jab SAN PBX se incoming call automated DID (`+911145678900`) par aayegi, LiveKit SIP Dispatch Rule call ko dispatch karke `customer-support-658` agent room mein connect kar dega.
