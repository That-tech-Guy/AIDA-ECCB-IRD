A.I.D.A. — Anguilla Inland Revenue Department Assistant
Flask Web Application

A.I.D.A. now runs only as a Flask web application.

LOCAL SETUP
===========
1. Install Python 3.11+ and open a terminal in this project folder.

2. Install the packages:
   python -m pip install -r requirements.txt

3. Configuration:
   - The returned project includes your migrated local .env settings.
   - For a fresh deployment, copy .env.example to .env and fill in the required values.
   - Never commit .env to GitHub.

4. Start A.I.D.A.:
   python app.py

5. Open:
   http://127.0.0.1:5000

PRODUCTION / RENDER
===================
Use this start command:
   gunicorn app:app

Set the same variables shown in .env.example in the hosting provider's environment settings.

MAIN FEATURES
=============
- Flask IRD website and A.I.D.A. chatbot
- Gemini text chat
- Multilingual English / Spanish / Simplified Chinese conversation
- Faster text-to-speech with retry/fallback and reliable conversational Voice Mode
- Official and fillable IRD form support
- Staff admin portal and editable deadlines/content
- IRD live support handoff
- Privacy redaction and feedback survey
- Optional Supabase persistence
- USL estimate tool
- Directions to the Anguilla Inland Revenue Department
- Optional end-of-chat transcript email

IMPORTANT
=========
The USL tool is an informational estimate only and is not an official tax assessment.
Account-specific tax balances and liabilities should be confirmed directly with IRD.

AGENTIC SERVICE PATHWAYS
========================
A.I.D.A. includes a deterministic service-orchestration layer in aida_agent.py.
It does not make tax decisions or access taxpayer accounts. Instead it:
- Detects the most likely IRD service pathway from the current conversation.
- Keeps the pathway across short follow-up questions.
- Adds contextual next-step buttons beneath relevant A.I.D.A. replies.
- Promotes live IRD handoff when the visitor asks for a person, asks an
  account-specific question, reaches an unverified limitation, or indicates
  the conversation has not resolved the issue.
- Records anonymous pathway/action events for the staff dashboard.

The pathway catalogue is stored in:
   data/conversation_pathways.json

Staff can review pathway adoption, next-step click rate, human-attention
signals and recent orchestration events in:
   /admin -> Agent Intelligence

AUDIO / VOICE RELIABILITY
=========================
- Listen buttons pre-warm Gemini TTS after an A.I.D.A. answer is generated,
  so audio is often ready by the time the visitor clicks Listen. Set
  AIDA_TTS_PREFETCH=false if you prefer to avoid background TTS requests.
- Gemini 3.1 Flash TTS remains the primary streaming voice model.
- GEMINI_TTS_FALLBACK_MODEL defaults to gemini-2.5-flash-preview-tts and is
  used when the primary TTS model is temporarily overloaded.
- Transient 429/500/502/503/504 speech failures are retried briefly.
- The default Voice Mode no longer depends on a long-lived Gemini Live
  WebSocket. It uses browser speech recognition -> the normal Flask/agentic
  chat pipeline -> the same configured Gemini TTS voice -> listens again.
- If TTS is temporarily unavailable, Voice Mode keeps the text answer visible
  and continues listening instead of ending the whole voice session.
