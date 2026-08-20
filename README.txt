A.I.D.A. — Anguilla Inland Revenue Department Assistant

A.I.D.A. is a Flask-based, multilingual AI service assistant built for the Anguilla Inland Revenue Department (IRD). It combines an IRD-focused Gemini chatbot with guided service pathways, contextual next-step buttons, forms support, a Universal Social Levy (USL) estimator, voice features, directions, live staff handoff, feedback collection, and a staff administration/analytics console.

1. What A.I.D.A. Can Do

Public chatbot

A visitor can use A.I.D.A. to:

Ask questions about Anguilla IRD services and obligations.

Continue a conversation without losing the current service context.

Use English, Spanish, or Simplified Chinese.

Receive query-specific suggested next steps rather than only generic buttons.

Follow guided service pathways for areas such as:

Universal Social Levy (USL)

Goods and Services Tax (GST)

Property Tax

Business licensing

Vehicle and driver licensing

Liquor licensing

Payments

Forms and applications

IRD contact/visit information

Compliance and good-standing questions

Open relevant official/fillable IRD forms.

Use the guided USL estimate tool.

Get directions to IRD using browser geolocation or a typed starting point.

Request a live handoff to an IRD staff member.

Leave the staff queue or explicitly End Staff Chat.

Listen to A.I.D.A. responses using Gemini text-to-speech.

Use turn-based Voice Mode:

Visitor speaks.

Browser speech recognition converts speech to text.

The normal Flask/A.I.D.A. agent pipeline processes the request.

A.I.D.A. replies using the configured TTS voice.

Voice Mode returns to listening.

Request an end-of-chat transcript by email when SMTP is configured.

Submit end-of-chat feedback/survey responses.

Use the chatbot on desktop and smaller mobile screens.

Agentic conversation layer

The service-orchestration layer is implemented in aida_agent.py and configured through data/conversation_pathways.json.

It is designed to make the chatbot behave like an IRD service guide, not an autonomous tax agent. The layer:

Detects the most likely service pathway from the visitor's question.

Keeps that pathway during short follow-up questions such as "What do I do next?".

Ranks next-step actions using the actual query.

Prefers a specific service action over a generic "browse forms" suggestion when possible.

Promotes human support for account-specific, unresolved, uncertain, or frustrated-user situations.

Logs anonymous pathway/action events for staff analytics.

A.I.D.A. does not claim access to taxpayer accounts and does not perform regulated account actions on behalf of a visitor.

Staff/Admin console

The staff console is available at:

http://127.0.0.1:5000/admin

After authentication, staff can use the console to manage or review:

IRD knowledge-base content

Tax deadlines

Forms catalogue

Managed text/content files

Uploaded managed files

Live-chat queue and active staff conversations

Visitor feedback and surveys

Community/query analytics

Agent Intelligence analytics

Service-pathway usage

Suggested-action click-through

Human-attention/handoff signals

Recent anonymous orchestration events

Downloadable analytics CSV files

2. High-Level Architecture

Visitor Browser
    |
    |-- HTML / CSS / JavaScript UI
    |-- language selection
    |-- browser speech recognition
    |-- geolocation
    |
    v
Flask Application (app.py)
    |
    |-- privacy filtering (privacy_guard.py)
    |-- service orchestration (aida_agent.py)
    |-- IRD knowledge + prompts
    |-- verified forms catalogue
    |-- Gemini text generation
    |-- Gemini TTS + fallback/retry
    |-- USL estimator
    |-- directions configuration
    |-- transcript email
    |
    +--> Admin / Live Support (admin_portal.py)
    |
    +--> Local CSV/JSON storage
    |
    +--> Optional Supabase persistence (aida_persistence.py)

The browser never needs the Gemini API key, Supabase server secret, SMTP password, or admin password. These remain server-side.

3. Main Project Files

app.py
    Main Flask application and public API routes.

aida_agent.py
    Service-pathway detection, next-step ranking, handoff signals,
    and anonymous agent-event analytics.

admin_portal.py
    Admin authentication, content management, analytics, live IRD
    support queue, and staff-side chat controls.

aida_persistence.py
    Optional Supabase persistence with local-file fallback.

privacy_guard.py
    Privacy/redaction helpers used before retaining/logging content.

master_prompt.txt
master_prompt_web_addendum.txt
    Core A.I.D.A. instructions.

IRD_Anguilla_Chatbot_Knowledge_Base.csv
IRD_Anguilla_Chatbot_Knowledge_Base_Web_Forms_Additions.csv
    IRD-focused chatbot knowledge.

data/conversation_pathways.json
    Agentic service pathways, multilingual triggers, and actions.

data/forms_catalog.json
    Form metadata used by the chatbot and admin tools.

data/IRD_Tax_Deadlines.csv
    Deadline information.

data/agent_events.csv
    Anonymous service-pathway/action events for Agent Intelligence.

static/js/chatbot.js
    Public chatbot, multilingual UI, voice, live-chat, suggestions,
    forms, directions, USL estimate, survey and notification logic.

static/js/admin.js
    Staff/admin dashboard behaviour.

static/css/style.css
static/css/admin.css
    Public and admin styling.

templates/index.html
templates/admin.html
    Flask templates.

SUPABASE_SETUP.sql
    Optional Supabase database-table setup.

.env.example
    Template for local/server configuration.

4. Local Installation

Prerequisites

For the full experience, the machine should have:

Python 3.11 or newer

pip

An internet connection for Gemini and other optional external services

A modern browser

A Google Gemini API key

Optional integrations require their own credentials:

Google Maps Embed API key

SMTP account/server

Supabase project

A virtual environment is optional. It is not required by this project.

Step 1 — Extract or clone the project

If using the ZIP, extract it and open a terminal inside the folder containing app.py.

Example on Windows PowerShell:

cd C:\path\to\aida-ird-chatbot

Example on macOS/Linux:

cd /path/to/aida-ird-chatbot

Step 2 — Install Python packages

Windows

py -m pip install --upgrade pip
py -m pip install -r requirements.txt

If py is not available, use:

python -m pip install --upgrade pip
python -m pip install -r requirements.txt

macOS/Linux

python3 -m pip install --upgrade pip
python3 -m pip install -r requirements.txt

The current project dependencies are defined in requirements.txt and include Flask, Google GenAI, Requests, python-dotenv and Gunicorn.

Step 3 — Create the local .env configuration

Do not place real keys directly in source code.

Windows PowerShell

Copy-Item .env.example .env

Windows Command Prompt

copy .env.example .env

macOS/Linux

cp .env.example .env

Open .env in a text editor and enter the required values.

5. Environment Variables

Core/full-install settings

GEMINI_API_KEY

Required for Gemini text responses and Gemini TTS.

GEMINI_API_KEY=your_real_key_here

ADMIN_PASSWORD

Required if the staff/admin dashboard will be used.

ADMIN_PASSWORD=choose_a_strong_admin_password

FLASK_SECRET_KEY

Used to secure Flask sessions, including admin authentication. The application can generate an in-memory fallback at startup, but a fixed strong value should be configured for a stable full installation.

Generate one locally with:

python -c "import secrets; print(secrets.token_hex(32))"

Then place it in .env:

FLASK_SECRET_KEY=paste_the_generated_value_here

Gemini model configuration

The supplied defaults are:

GEMINI_MODEL_NAME=gemini-3.1-flash-lite
GEMINI_TTS_MODEL=gemini-3.1-flash-tts-preview
GEMINI_TTS_FALLBACK_MODEL=gemini-2.5-flash-preview-tts
GEMINI_TTS_VOICE=Kore
AIDA_TTS_PREFETCH=true
GEMINI_LIVE_MODEL=gemini-3.1-flash-live-preview
AIDA_SPOKEN_NAME=Aida
ANGUILLA_SPOKEN_NAME=Anguilla

GEMINI_LIVE_MODEL remains in configuration for the existing Live-token endpoint, but the normal visitor Voice Mode is intentionally turn-based for greater reliability and to keep the same A.I.D.A. prompt, knowledge and TTS voice.

TTS prefetch

With:

AIDA_TTS_PREFETCH=true

A.I.D.A. can prepare speech shortly after generating a response so the Listen button can start faster.

Set it to false if background TTS requests are not desired.

6. Start the Application

Windows/macOS/Linux local development

From the project folder:

python app.py

On Windows, this can also be:

py app.py

The application listens locally at:

http://127.0.0.1:5000

Open that address in the browser.

Staff dashboard

http://127.0.0.1:5000/admin

Log in using the ADMIN_PASSWORD configured in .env.

7. First-Run Health Check

Before testing the UI, open:

http://127.0.0.1:5000/api/health

The endpoint deliberately reports configuration status without exposing secret values.

Useful fields include:

status

gemini_configured

gemini_tts_configured

master_prompt_loaded

primary_knowledge_loaded

forms_catalog_loaded

supabase_persistence_configured

admin_configured

current Gemini/TTS model names

For a normal core installation, confirm at minimum:

status = ok
gemini_configured = true
primary_knowledge_loaded = true
forms_catalog_loaded = true
admin_configured = true

supabase_persistence_configured may remain false when running only with local files.

8. How to Test the Full Bot Locally

Use this checklist after installation.

A. Core text chat

Open http://127.0.0.1:5000.

Start a chat.

Ask an IRD-related question.

Confirm Gemini returns an answer.

Ask a follow-up such as "What do I do next?" and confirm the service context continues.

B. Smart suggested next steps

Try specific questions rather than only broad ones.

Examples:

Which form do I need to transfer my car?
I want to cancel my GST registration.
What time does IRD close?
I want to object to my Property Tax assessment.
How much USL would I pay on EC$3,500 a month?

The next-step buttons should reflect the actual service/query rather than always showing generic forms actions.

C. Multilingual experience

Restart/end the current chat and test:

English

Spanish

Simplified Chinese

Check both the generated answer and the surrounding interactive UI/cards/buttons.

D. USL estimator

Open the USL estimate feature or trigger it from a relevant conversation.

Verify that:

employee/self-employed logic appears correctly;

the result is identified as an estimate;

it does not claim to be an official assessment.

E. Forms

Ask for a known IRD form and verify the chatbot can surface the official/fillable form resources from the project catalogue.

F. IRD live-support handoff

For the easiest local test, use two browser windows.

Visitor window

Start a chat.

Choose/trigger Ask IRD staff.

Complete the handoff information.

Staff window

Open /admin.

Log in.

Open the live-support area.

Accept the queued visitor.

Exchange messages.

Then test both endings:

Visitor uses End Staff Chat / Leave IRD Queue.

Staff ends the conversation from the admin dashboard.

The visitor should be returned to normal A.I.D.A. chat rather than being trapped in the handoff.

G. Listen / TTS

Ask A.I.D.A. a question.

Click the Listen button.

Confirm WAV audio plays using the configured voice.

The server has short retries for temporary 429/5xx TTS failures and can fall back to GEMINI_TTS_FALLBACK_MODEL.

H. Voice Mode

Allow microphone permission when the browser asks.

Start Voice Mode.

Speak a question.

Confirm the recognized text goes through the normal A.I.D.A. chat pipeline.

Confirm the reply is spoken.

Confirm A.I.D.A. returns to listening rather than ending the entire session after one turn.

Voice input depends on the browser exposing the Web Speech/SpeechRecognition API. If the microphone button is unavailable or recognition never starts, test in another modern browser and confirm microphone permission is enabled for localhost.

I. Directions

Test both:

Use my location — requires browser location permission.

Manually typed starting location.

Without a Maps Embed API key, the chatbot can still provide the route-link fallback.

J. Transcript email

This requires SMTP configuration. End a conversation and request a transcript.

Confirm the email arrives and that the feedback/survey flow still appears afterward.

K. Agent Intelligence

After several conversations, open /admin and inspect the Agent Intelligence section.

Confirm it shows pathway/action activity such as:

guided responses;

suggestions shown;

suggested-action click rate;

detected service pathways;

human-attention signals;

live-support clicks;

recent anonymous agent events.

9. Optional Google Maps Setup

Set:

GOOGLE_MAPS_EMBED_API_KEY=your_key_here

This enables embedded Google Maps directions where supported by the feature.

If it is not configured, the rest of A.I.D.A. still works and the directions feature retains its external-route fallback.

The configured IRD destination in the application is the Inland Revenue Department at the Former NBA Building, Ground Floor, The Valley, Anguilla.

10. Optional Transcript Email / SMTP Setup

Configure these values in .env:

SMTP_HOST=
SMTP_PORT=587
SMTP_USERNAME=
SMTP_PASSWORD=
SMTP_FROM_EMAIL=
SMTP_USE_SSL=false
SMTP_USE_TLS=true

Use the settings supplied by the chosen mail provider.

Typical configuration uses either:

TLS/STARTTLS on the provider's TLS port; or

SSL on the provider's SSL port.

Do not enable incompatible SSL/TLS combinations. The credentials must remain server-side.

If SMTP is not configured, the rest of the chatbot continues to operate normally.

11. Optional Supabase Persistence

A.I.D.A. can run locally without Supabase using the existing CSV/JSON files. Supabase is most useful when a hosted deployment needs staff-managed content and live-support state to survive restarts or an ephemeral filesystem.

Database setup

Create a Supabase project.

Open SQL Editor.

Run the contents of:

SUPABASE_SETUP.sql

The SQL creates:

aida_live_sessions

aida_managed_files

and enables row-level security without creating public browser policies.

Storage bucket

The SQL file creates the database tables, but the application also expects a Supabase Storage bucket.

Create a bucket matching:

SUPABASE_BUCKET=aida-content

or change SUPABASE_BUCKET to the bucket name you created.

Environment settings

SUPABASE_URL=https://your-project.supabase.co
SUPABASE_SECRET_KEY=your_server_secret_key
SUPABASE_BUCKET=aida-content

The code also accepts SUPABASE_SERVICE_ROLE_KEY as a backwards-compatible alternative when SUPABASE_SECRET_KEY is not supplied.

Never expose a Supabase secret/service-role key in browser JavaScript. A.I.D.A. uses it only from server-side Python.

What Supabase is used for

When configured, it supports:

live-chat session persistence;

managed-file metadata;

storage/restoration of staff-managed content.

When unavailable, the application falls back to local storage where implemented.

12. Local Data and Managed Content

Important local data includes:

data/IRD_Analytics_Log.csv
data/aida_web_survey.csv
data/live_chat_queue.json
data/agent_events.csv
data/IRD_Tax_Deadlines.csv
data/forms_catalog.json

The admin portal can also manage selected content files such as the knowledge base, prompts, forms catalogue, deadlines, images and fillable forms.

If the application is hosted on a platform with an ephemeral filesystem, configure persistence before relying on local admin edits to survive redeployment/restart.

13. Production / Render-Style Deployment

For a Linux-based production host that supports Gunicorn, use:

gunicorn app:app

Do not upload a real .env file to a public repository. Configure the same variables from .env.example through the hosting provider's secret/environment-variable settings.

At minimum, production should configure:

GEMINI_API_KEY
ADMIN_PASSWORD
FLASK_SECRET_KEY

Then add Maps, SMTP and Supabase values only for the optional features being deployed.

For hosted staff-managed content/live support, Supabase persistence is strongly preferable to depending only on a temporary server filesystem.

14. Security and Privacy Notes

.env is ignored by Git and should stay private.

Gemini API keys must remain server-side.

Supabase secret/service-role keys must remain server-side.

SMTP credentials must remain server-side.

Use a strong ADMIN_PASSWORD.

Use a long random FLASK_SECRET_KEY.

A.I.D.A. should not be described as having access to a visitor's private tax account.

USL calculations are informational estimates, not official assessments.

Account-specific balances, status, refunds, liabilities or authoritative decisions should be escalated to IRD staff.

The agent layer recommends safe next actions; it does not autonomously submit regulated transactions.

Privacy/redaction helpers are implemented in privacy_guard.py.

15. Useful API Endpoints

Public/application endpoints include:

GET  /api/health
GET  /api/forms
POST /api/chat
POST /api/agent-event
POST /api/survey
POST /api/email-transcript
POST /api/tax-estimate
GET  /api/ird-map-config
GET  /api/speech/status
POST /api/speech
POST /api/speech/stream
POST /api/voice-live/token

Live-support endpoints include:

POST /api/live-chat/request
GET  /api/live-chat/status
POST /api/live-chat/message
POST /api/live-chat/end

Staff/admin endpoints are protected by the admin session and are implemented in admin_portal.py.

16. Extending A.I.D.A.

Add or refine conversation pathways

Start with:

data/conversation_pathways.json

The pathway engine itself is in:

aida_agent.py

When editing pathways:

prefer specific service triggers over broad words;

provide multilingual trigger/action text where appropriate;

keep actions tied to capabilities the application actually has;

avoid suggesting that A.I.D.A. can access private taxpayer records.

Update chatbot knowledge

Primary knowledge:

IRD_Anguilla_Chatbot_Knowledge_Base.csv

Additional web/forms knowledge:

IRD_Anguilla_Chatbot_Knowledge_Base_Web_Forms_Additions.csv

The admin console also provides staff-facing management tools for supported content.

Update forms

Catalogue:

data/forms_catalog.json

Fillable files:

static/forms/fillable/

Update front-end behaviour

static/js/chatbot.js
static/css/style.css
templates/index.html

Update staff dashboard

admin_portal.py
static/js/admin.js
static/css/admin.css
templates/admin.html

17. Troubleshooting

ModuleNotFoundError

Install the project dependencies again:

python -m pip install -r requirements.txt

Chatbot loads but Gemini does not answer

Check:

/api/health

Confirm gemini_configured is true, then verify GEMINI_API_KEY in .env.

TTS returns 503 UNAVAILABLE or high-demand errors

The application already retries temporary speech failures and can use GEMINI_TTS_FALLBACK_MODEL.

If the failure persists:

wait and retry;

confirm the Gemini key is valid;

confirm the configured TTS models are available to the account;

inspect the Flask terminal log for the server-side error.

A TTS outage should not prevent the text answer from remaining available.

Listen button feels slow

Confirm:

AIDA_TTS_PREFETCH=true

The browser may still need to wait when audio was not prefetched or the upstream TTS service is busy.

Voice Mode cannot hear the visitor

Check:

browser microphone permission;

operating-system microphone permission;

that the browser exposes SpeechRecognition/Web Speech APIs;

that another application is not exclusively using the microphone.

Voice Mode is turn-based by design and uses the same A.I.D.A. chat/agent pipeline as typed chat.

Maps do not embed

Check GOOGLE_MAPS_EMBED_API_KEY.

The route-link fallback should still be available without the embedded map key.

Transcript email does not send

Check all SMTP_* settings and the mail provider's required SSL/TLS mode.

SMTP is optional; failure should not disable normal chat.

Admin login says it is not configured

Set:

ADMIN_PASSWORD=...
FLASK_SECRET_KEY=...

Restart Flask after changing .env.

Staff-managed content disappears after hosted restart

Local files may not persist on an ephemeral host. Configure Supabase and verify /api/health reports:

supabase_persistence_configured = true

Port 5000 is already in use

Use the Flask CLI on another port:

python -m flask --app app run --port 5001

Then open:

http://127.0.0.1:5001

18. Optional Source-Level Checks

Python syntax check:

python -m py_compile app.py admin_portal.py aida_agent.py aida_persistence.py privacy_guard.py

If Node.js is installed, the main browser JavaScript can also be syntax-checked with:

node --check static/js/chatbot.js
node --check static/js/admin.js

19. Quick Setup Summary

For a new technical user who only wants the shortest route to a working local installation:

# 1. Open terminal in the project directory

# 2. Install dependencies
python -m pip install -r requirements.txt

# 3. Copy configuration template
# Windows: copy .env.example .env
# macOS/Linux: cp .env.example .env

# 4. Edit .env and set at least:
# GEMINI_API_KEY
# ADMIN_PASSWORD
# FLASK_SECRET_KEY

# 5. Start
python app.py

# 6. Open
# http://127.0.0.1:5000
# http://127.0.0.1:5000/admin
# http://127.0.0.1:5000/api/health

For the fully integrated setup, additionally configure:

GOOGLE_MAPS_EMBED_API_KEY for embedded directions;

SMTP_* for transcript email;

SUPABASE_* plus SUPABASE_SETUP.sql and the storage bucket for persistent hosted content/live support.

Project Purpose

A.I.D.A. is intended to reduce the effort involved in finding public Anguilla IRD information, guide visitors toward the correct service or form, and make it obvious when official staff assistance is the appropriate next step.

It is an assistance and navigation layer — not a replacement for an official taxpayer account system or an IRD officer's authoritative decision.