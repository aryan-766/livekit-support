# 🚀 100% FREE & Minimum Latency Deployment Guide
## Ambrane AI Voice Customer Support Agent

Yeh guide aapko poore voice agent system ko **100% FREE** bina kisi credit card ke chalane, API keys lene, free server par deploy karne aur **sub-500ms minimum latency** achieve karne ka tarika bataati hai.

---

## 🎁 1. FREE API Keys & Free Tier Signup Links

Sabhi services ke free tiers easily mil jaate hain:

| Component | Free Provider | Free Tier Limit | Signup Link | Latency |
| :--- | :--- | :--- | :--- | :--- |
| **WebRTC & SIP Server** | **LiveKit Cloud** | 50 GB Bandwidth/mo, 1000 Mins/mo (Free forever) | [cloud.livekit.io](https://cloud.livekit.io) | **~30-50 ms** |
| **Ultra-Fast LLM** | **Groq Cloud** | Llama 3.3 70B (30 RPM, 14,400 Requests/day FREE) | [console.groq.com](https://console.groq.com) | **~100-150 ms** ⚡ (Fastest) |
| **STT Speech-To-Text** | **Deepgram** | $200 Free Credit (~200+ Hours of Voice free) | [console.deepgram.com](https://console.deepgram.com) | **~120 ms** |
| **LLM Backup** | **Google Gemini AI** | Gemini 2.5 Flash (15 RPM, 1M TPM FREE) | [aistudio.google.com](https://aistudio.google.com) | **~180 ms** |
| **TTS Text-To-Speech** | **Cartesia / Deepgram** | Included in Deepgram Free Credit / Cartesia Trial | Deepgram / Cartesia Console | **~150 ms** |

---

## 🔑 2. Complete 100% FREE `.env` Setup

Copy karke `.env` file mein daalein aur apni free keys paste karein:

```env
# ------------------------------------------------------------------------------
# 1. LIVEKIT CLOUD FREE CREDENTIALS (from cloud.livekit.io Project Settings)
# ------------------------------------------------------------------------------
LIVEKIT_URL=wss://your-project-subdomain.livekit.cloud
LIVEKIT_API_KEY=APIxxxxxxxxx
LIVEKIT_API_SECRET=secxxxxxxxxxxxxxxxxxxxxxxxx

# ------------------------------------------------------------------------------
# 2. FREE AI PROVIDERS (Groq + Deepgram)
# ------------------------------------------------------------------------------
GROQ_API_KEY=gsk_xxxxxxxxxxxxxxxxxxxxxxxxxxxx
DEEPGRAM_API_KEY=xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx

# Optional Backups:
GOOGLE_API_KEY=AIzaSyxxxxxxxxxxxxxxxxxxxx
OPENAI_API_KEY=

# ------------------------------------------------------------------------------
# 3. LOCAL LLM ON AWS (Set to false for Groq free cloud mode)
# ------------------------------------------------------------------------------
USE_LOCAL_LLM=false
LOCAL_LLM_URL=http://localhost:8000/v1
LOCAL_LLM_MODEL=meta-llama/Llama-3.1-8B-Instruct

# ------------------------------------------------------------------------------
# 4. SAN SOFTWARE SIP TRUNK (Optional for Phone Call Testing)
# ------------------------------------------------------------------------------
SAN_SIP_SERVER_HOST=pbx.sansoftware.com
SAN_SIP_SERVER_PORT=5060
SAN_SIP_USERNAME=san_livekit_user
SAN_SIP_PASSWORD=your_password
SAN_SIP_PHONE_NUMBER=+911145678900
LIVEKIT_SIP_URI=sip.livekit.cloud
```

---

## 🌐 3. FREE Cloud Server Deployment (24/7 Running)

LiveKit Agent workers ko kisi incoming public IP ya ngrok ki zarurat nahi hoti hai, kyunki woh **outbound WebSockets** use karte hain.

### Option A: Render.com (Recommended 100% Free Hosting)
1. **GitHub Repository Push**: Apne code ko GitHub repository par upload karein.
2. **Render Signup**: [render.com](https://render.com) par free account banayein.
3. **New Background Worker**:
   - Create **New Background Worker** -> Connect GitHub Repo.
   - **Environment**: Python 3.10+
   - **Build Command**: `pip install -r requirements.txt`
   - **Start Command**: `python agent.py start`
4. **Add Environment Variables**: `.env` wali saari keys Render dashboard ke **Environment** section mein add kar dein.
5. **Deploy**: Click **Create Background Worker**. Agent 24/7 free chalne lagega!

---

### Option B: Koyeb / Fly.io (Alternative Free Hosting)
- **Koyeb**: [koyeb.com](https://koyeb.com) (Free 512 MB RAM instance).
- Start command: `python agent.py start`

---

### Option C: Instant Local Demo (Zero Hosting Needed)
Laptop par agent worker run karke instant demo test karein:

```bash
.\venv\Scripts\python.exe agent.py dev
```

---

## 🧪 4. Live Demo Kaise Dekhein (Minimum Latency Test)

1. [agents-playground.livekit.io](https://agents-playground.livekit.io) open karein.
2. Apne **LiveKit URL**, **API Key**, aur **API Secret** enter karein.
3. **Connect** par click karein.
4. Voice Agent **Aasha** se baat karein:
   - *"Mera power bank charge nahi ho raha, reset kaise karu?"*
   - *"Mera order status track karna hai, order id 12345"*
   - *"TWS earbuds ka ek side kaam nahi kar raha"*

---

## ⚡ 5. Latency Breakdown Summary

| Component | Provider | Latency |
| :--- | :--- | :--- |
| **STT (Voice to Text)** | Deepgram Nova-3 | **~120 ms** |
| **LLM (Reasoning & Tool Call)** | Groq Llama 3.3 70B | **~130 ms** |
| **Local RAG KB Search** | Zero-Embedding Index | **~0.14 ms** |
| **TTS (Text to Speech)** | Cartesia / Deepgram Aura | **~180 ms** |
| **Total Voice Response Time** | **Full Pipeline** | **~430 ms (< 0.5 sec!)** 🚀 |
