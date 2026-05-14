# 🎫 ITSM Assistant Bot

An AI-powered IT Service Management chatbot built with Streamlit and Claude AI. Ask it anything about incident response, change management, SLAs, or ITIL — and get expert answers instantly.

---

## The Problem It Solves

IT teams waste time hunting through wikis, runbooks, and Confluence pages during incidents. Junior engineers don't always know the right escalation path at 2 AM. This bot acts as an always-available ITSM consultant: give it a situation, get a structured, actionable response.

**Without this bot:** Engineer Googles "P1 escalation process", finds a 3-year-old PDF, calls the wrong person.  
**With this bot:** Ask in plain English, get a prioritized action list in seconds.

---

## What It Does

- **Incident guidance** — P1/P2/P3 response playbooks, escalation timelines, stakeholder communication templates
- **Change management** — Standard / Normal / Emergency change types, CAB process, risk assessment
- **SLA reference** — Priority definitions, response/resolution targets, breach prevention
- **Problem management** — RCA methods (5 Whys, Fishbone), Post-Incident Review templates
- **Live system prompt editing** — Change the bot's persona in the sidebar without restarting
- **Context window meter** — Visual progress bar showing how full the conversation history is
- **Demo mode** — Runs completely free with pre-built responses; no API key needed to explore

---

## Tech Stack

| Layer | Technology |
|-------|-----------|
| UI | [Streamlit](https://streamlit.io) |
| AI model | Claude Haiku (`claude-haiku-4-5`) via Anthropic API |
| Prompt caching | `cache_control: ephemeral` — ~90% cost reduction on repeated calls |
| Config | `python-dotenv` — `.env` file for secrets |
| Language | Python 3.10+ |

---

## Project Structure

```
itsm-assistant-bot/
├── app.py              # Main Streamlit app (single file)
├── requirements.txt    # Python dependencies
├── .env.example        # Template — copy to .env and fill in secrets
├── .env                # Your secrets (gitignored)
└── README.md
```

---

## Running Locally

### 1. Clone and install

```bash
git clone https://github.com/YOUR_USERNAME/itsm-assistant-bot.git
cd itsm-assistant-bot
pip install -r requirements.txt
```

### 2. Configure environment

```bash
cp .env.example .env
```

Edit `.env`:

```env
ANTHROPIC_API_KEY=sk-ant-...   # get from console.anthropic.com
DEMO_MODE=true                 # set to false to use real Claude
```

### 3. Run

```bash
streamlit run app.py
```

Opens at `http://localhost:8501`

---

## Demo Mode vs Real AI

| | Demo Mode (`DEMO_MODE=true`) | Live Mode (`DEMO_MODE=false`) |
|---|---|---|
| API key needed | No | Yes |
| Responses | Pre-built, keyword-triggered | Real Claude AI |
| Cost | Free | ~$0.0005 per exchange |
| Topics covered | P1, Change, SLA, RCA | Any ITSM question |

Switch between modes by editing `DEMO_MODE` in `.env` and restarting the app.

---

## Screenshots

> **Add your own screenshots here.**

| Chat interface | Sidebar stats |
|---|---|
| _(screenshot)_ | _(screenshot)_ |

To capture: run the app, press `Cmd+Shift+4` (Mac) or `Win+Shift+S` (Windows), save to a `screenshots/` folder, then update the paths above:

```md
![Chat](screenshots/chat.png)
![Sidebar](screenshots/sidebar.png)
```

---

## Key Concepts Demonstrated

This project is a practical reference for five Claude API patterns:

1. **`st.session_state`** — persisting conversation history across Streamlit reruns
2. **Messages array** — sending the full conversation to Claude every call (it has no memory)
3. **System prompts** — shaping AI behavior with a hidden persona
4. **Prompt caching** — `cache_control: ephemeral` cuts costs ~90% for a stable system prompt
5. **Demo mode** — iterate on UI/UX without burning API credits

---

## Cost Estimate

Using `claude-haiku-4-5` with prompt caching:

- Typical ITSM Q&A ≈ 500 tokens → **~$0.0005 per exchange**
- 1,000 questions/month → **~$0.50/month**
- The system prompt (≈400 tokens) is cached after the first call — you pay for it once per 5-minute window, not every message

---

## License

MIT
