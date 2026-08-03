# 🎙️ Ambrane AI Troubleshooting & Customer Support Agent

An intelligent, production-ready **Multilingual (Hindi & English) Real-Time Voice Support Assistant** built with LiveKit Voice Pipeline, Deepgram Nova-3 STT, LLM (Groq / Local AWS vLLM / Gemini), and Cartesia Sonic-3 TTS.

---

## 🌟 Core System Architecture

```
Customer (Hindi / English / Hinglish)
      │
      ▼
LiveKit Voice Agent (agent.py)
      │
 ┌────┼───────────────────────────┐
 ▼    ▼                           ▼
Knowledge Base Retrieval      Order Status Tracking      Human Escalation & Safety Engine
(Zero Embeddings RAG)         (NimbusPost Aggregator)     (SAN PBX Priority Handoff)
```

---

## 📋 System Capabilities & Rules

1. **Multilingual Auto-Detect**: Detects whether customer speaks Hindi, English, or Hinglish and responds in the same language.
2. **Technical Support Executive Persona**: Experienced, empathetic, concise (1-4 short sentences per turn), asking only 1 question at a time.
3. **Troubleshooting Process**:
   - Understands issue -> Searches Knowledge Base -> Guides 1 step at a time -> Waits for customer response.
   - Never invents technical information or skips steps.
4. **Safety Hazard Rules**:
   - Battery swelling, overheating, smoke, burning smell, or electric shock -> Immediately advises customer to stop using product & transfers call to safety specialist.
5. **Human Escalation Rules**:
   - Explicit human request or complaint registration.
   - Frustrated customer or troubleshooting failed after 3 attempts.
   - Outside Knowledge Base scope or safety hazards.
6. **Zero-Embedding Knowledge Base Retrieval**:
   - Sub-millisecond keyword relevance index (`0.14 ms`) without vector embedding API costs.

---

## 🚀 Execution Commands

### Start LiveKit Voice Agent Worker
```bash
.\venv\Scripts\python.exe agent.py dev
```

### Run Web Scraper for Website Knowledge Base
```bash
.\venv\Scripts\python.exe scrape_knowledge.py
```

### Run Latency & Performance Benchmark
```bash
.\venv\Scripts\python.exe benchmark_latency.py
```

### Run Interactive CLI Simulator
```bash
.\venv\Scripts\python.exe simulate_call.py
```

---

## 🎁 100% Free Hosting & Free API Keys Guide

Full guide for 100% free cloud deployment on Render/Koyeb, free API key signups, and minimum latency setup: [FREE_SETUP_GUIDE.md](file:///c:/Users/Ambn/Desktop/livekit_support/FREE_SETUP_GUIDE.md).



