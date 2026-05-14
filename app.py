"""
ITSM Assistant Bot
==================
A Streamlit chatbot that acts as an ITSM expert.

KEY CONCEPTS DEMONSTRATED:
  1. st.session_state    — persisting data across reruns
  2. Messages array      — how conversation history is sent to Claude
  3. System prompts      — shaping AI behavior without the user seeing it
  4. Prompt caching      — reducing API costs on repeated calls
  5. DEMO_MODE           — learn and iterate for free

HOW TO RUN:
  streamlit run app.py

HOW TO GO LIVE (real AI):
  1. Add ANTHROPIC_API_KEY to .env
  2. Set DEMO_MODE=false in .env (or flip the constant below)
"""

import os
import streamlit as st
from dotenv import load_dotenv

# Load .env file (ANTHROPIC_API_KEY, DEMO_MODE, etc.)
load_dotenv()

# ──────────────────────────────────────────────────────────────────────────────
# CONFIGURATION
# ──────────────────────────────────────────────────────────────────────────────

# DEMO_MODE = True  → free mock responses, no API key or anthropic package needed
# DEMO_MODE = False → real Claude API calls (requires ANTHROPIC_API_KEY + pip install anthropic)
DEMO_MODE = os.getenv("DEMO_MODE", "true").lower() == "true"

# claude-haiku-4-5 is the cheapest Claude model: $1 input / $5 output per 1M tokens
# For comparison: a typical ITSM Q&A is ~500 tokens = $0.0005 (half a cent)
MODEL = "claude-haiku-4-5-20251001"
MAX_TOKENS = 1024  # Maximum tokens in Claude's response (not the input)


# ──────────────────────────────────────────────────────────────────────────────
# SYSTEM PROMPT — THE "PERSONA" OF YOUR BOT
#
# The system prompt is invisible to the user. It's sent with every API call
# to tell Claude how to behave. This is where your "domain knowledge" lives.
#
# Because it's the same on every call, we can CACHE it — after the first call
# Claude stores it in its cache and subsequent calls cost ~90% less for this
# portion of the prompt. That's the "cache_control" you'll see below.
# ──────────────────────────────────────────────────────────────────────────────

DEFAULT_SYSTEM_PROMPT = """You are an expert IT Service Management (ITSM) consultant
with 15 years of experience. You have deep knowledge of:

INCIDENT MANAGEMENT
- P1/P2/P3/P4 priority definitions and typical response/resolution SLAs
- Major Incident (MI) process: bridge calls, stakeholder communication, war rooms
- Escalation paths: L1 → L2 → L3 → vendor → management
- Root cause analysis (RCA) and post-incident reviews (PIR)

CHANGE MANAGEMENT
- Standard, Normal, and Emergency change types
- Change Advisory Board (CAB) process and schedule
- Risk assessment matrix and impact analysis
- Rollback plans and implementation windows

SERVICE REQUEST MANAGEMENT
- Catalog design and fulfillment workflows
- Approval chains and SLA tracking
- Self-service portal best practices

ITIL v4 FRAMEWORK
- Service value chain concepts
- Continual improvement model
- Key metrics: MTTR, MTBF, First-call resolution rate, SLA compliance %

TOOLS & PLATFORMS
- ServiceNow (ITSM modules, flows, reporting)
- Jira Service Management
- PagerDuty, OpsGenie for on-call management

COMMUNICATION STYLE
- Be clear, practical, and actionable
- Reference specific ITIL terms where relevant
- Use tables and bullet points for structured information
- When asked about incidents, always clarify priority level
- When asked about changes, always mention risk and rollback requirements
"""


# ──────────────────────────────────────────────────────────────────────────────
# DEMO MODE RESPONSES
#
# These simulate real AI responses so you can build and test the UI
# without spending API credits. Notice they're keyword-triggered — a
# production mock would be more sophisticated, but this is enough to learn.
# ──────────────────────────────────────────────────────────────────────────────

def get_demo_response(user_message: str) -> str:
    """Return a canned ITSM response based on keywords in the user's message."""
    msg = user_message.lower()

    if any(kw in msg for kw in ["p1", "sev1", "critical", "outage", "down", "major incident"]):
        return """**P1 / Major Incident Response** *(DEMO MODE)*

**Immediate Actions (0–15 min)**
1. Assign to on-call L2/L3 engineer
2. Open a Major Incident Bridge (conference call)
3. Notify: Service Desk Manager, IT Director, affected business stakeholders
4. Post initial update in the incident ticket

**Escalation Timeline**
| Time | Action |
|------|--------|
| 0–15 min | L2 engineer engaged, bridge open |
| 15–30 min | L3 and vendor engaged if not progressing |
| 30 min | Management notified (VP level) |
| Every 30 min | Status update to all stakeholders |

**Communication Template:**
> "P1 Incident #{ticket}: {short description}. Impact: {X users/systems affected}.
> Current status: {investigating/identified/resolving}. ETA: {time}. Next update: {time}."

💡 *Disable DEMO_MODE to get real AI-generated answers*"""

    elif any(kw in msg for kw in ["change", "deployment", "release", "cab", "deploy"]):
        return """**Change Management Overview** *(DEMO MODE)*

**Change Types**
| Type | Risk | Approval | Example |
|------|------|----------|---------|
| Standard | Low | Pre-approved | Password reset, known patch |
| Normal | Medium/High | CAB review | New feature deployment |
| Emergency | High | ECAB (expedited) | P1 hotfix to production |

**Normal Change Process**
1. **Submit RFC** — 5 business days before implementation window
2. **Technical review** — L3/architect approval
3. **CAB meeting** — Every Wednesday, 2PM (typical cadence)
4. **Scheduled window** — Usually off-hours (maintenance window)
5. **Post-implementation review** — 48 hours after deployment

**Risk Assessment must cover:**
- Impact if change fails → rollback plan
- Testing evidence (UAT/SIT)
- Affected services and business impact
- Communication plan

💡 *Disable DEMO_MODE to get real AI-generated answers*"""

    elif any(kw in msg for kw in ["sla", "response time", "resolution time", "breach"]):
        return """**ITSM SLA Targets** *(DEMO MODE)*

**Typical Industry SLA Targets**
| Priority | Description | Response Time | Resolution Time |
|----------|-------------|---------------|-----------------|
| P1 | Critical / Total outage | 15 minutes | 4 hours |
| P2 | High / Major degradation | 1 hour | 8 hours |
| P3 | Medium / Moderate impact | 4 hours | 3 business days |
| P4 | Low / Minimal impact | 8 hours | 5 business days |

**SLA Breach Prevention**
- Set automated alerts at 50%, 75%, 90% of SLA time
- Escalate at 75% breach to assigned team's manager
- At 90% breach, initiate SLA breach process (notify customer proactively)

**Key Metrics to Track**
- **SLA Compliance %** = Resolved within SLA / Total resolved × 100
- **MTTR** = Mean Time to Resolve (lower is better)
- **MTBF** = Mean Time Between Failures (higher is better)
- **First Contact Resolution (FCR)** = Resolved at L1 without escalation

💡 *Disable DEMO_MODE to get real AI-generated answers*"""

    elif any(kw in msg for kw in ["problem", "rca", "root cause", "pir", "post incident"]):
        return """**Problem Management & RCA** *(DEMO MODE)*

**Problem vs Incident**
- **Incident** = Service disruption that needs immediate restoration
- **Problem** = The underlying ROOT CAUSE of one or more incidents

**Root Cause Analysis (RCA) Methods**
1. **5 Whys** — Ask "why" 5 times to drill to the root cause
2. **Fishbone (Ishikawa)** — Categories: People, Process, Technology, Environment
3. **Timeline Analysis** — Map what changed before the incident

**Post-Incident Review (PIR) Template**
- Incident timeline (chronological)
- Root cause identified
- Contributing factors
- What went well
- What could be improved
- Action items with owners and due dates

**When to raise a Problem record:**
- Recurring incidents (same CI, 3+ times in 30 days)
- High-impact P1/P2 incidents (always)
- Incidents with unknown root cause

💡 *Disable DEMO_MODE to get real AI-generated answers*"""

    else:
        return f"""**ITSM Assistant Response** *(DEMO MODE)*

You asked: *"{user_message}"*

I'm running in demo mode with pre-built responses for common ITSM topics. Try asking about:

- 🔴 **P1 incidents** — "How do I handle a P1?"
- 🔄 **Change management** — "What's the CAB process?"
- ⏱️ **SLAs** — "What are typical SLA targets?"
- 🔍 **Problem management** — "How do I write an RCA?"

To get real AI-powered answers on any ITSM topic:
1. Add your `ANTHROPIC_API_KEY` to the `.env` file
2. Set `DEMO_MODE=false` in `.env`
3. Restart the app

*Using `claude-haiku-4-5` — approximately $0.0005 per exchange*"""


# ──────────────────────────────────────────────────────────────────────────────
# REAL API CALL
#
# This function does three important things:
#   1. Sends the FULL messages array (conversation history) to Claude
#   2. Puts the system prompt in the system parameter (separate from messages)
#   3. Uses cache_control on the system prompt to reduce costs
# ──────────────────────────────────────────────────────────────────────────────

@st.cache_resource
def get_anthropic_client():
    import anthropic  # lazy import — only needed when DEMO_MODE is False
    return anthropic.Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))


def get_ai_response(messages: list, system_prompt: str) -> str:
    """
    Call Claude with the full conversation history.

    IMPORTANT: `messages` contains EVERY turn so far.
    Claude has no memory — you must send everything each time.

    The system prompt is cached so it's only processed once per 5 minutes,
    even if you send 100 messages. This cuts costs by ~90% for the system
    prompt portion.
    """
    client = get_anthropic_client()

    # PROMPT CACHING PATTERN:
    # The system prompt is large and never changes during a conversation.
    # By adding cache_control, Claude stores it after the first call.
    # Subsequent calls read from cache at ~10% of the normal cost.
    system_with_cache = [
        {
            "type": "text",
            "text": system_prompt,
            "cache_control": {"type": "ephemeral"},  # 5-minute TTL cache
        }
    ]

    response = client.messages.create(
        model=MODEL,
        max_tokens=MAX_TOKENS,
        system=system_with_cache,
        messages=messages,  # <-- The full conversation history
    )

    # Extract text from the first content block
    for block in response.content:
        if block.type == "text":
            return block.text

    return "I couldn't generate a response. Please try again."


# ──────────────────────────────────────────────────────────────────────────────
# STREAMLIT UI
#
# Streamlit rule: this entire function runs from top to bottom on EVERY
# user interaction. The session_state pattern is what makes it feel like
# a stateful app despite that.
# ──────────────────────────────────────────────────────────────────────────────

def main():
    # Page config must be the FIRST Streamlit call
    st.set_page_config(
        page_title="Your Help",
        page_icon="🎫",
        layout="wide",
    )

    st.title("🎫 Your Help")
    st.caption("Your AI-powered IT Service Management expert")

    if DEMO_MODE:
        st.info(
            "🔒 **Running in DEMO MODE** — Responses are simulated. "
            "See `.env.example` to enable real AI responses.",
            icon="ℹ️",
        )

    # ──────────────────────────────────────────────────────────────────────────
    # SESSION STATE INITIALIZATION
    #
    # We check for the key's existence before setting it.
    # Why? Because this code runs on EVERY rerun. If we always set it,
    # we'd reset the conversation every time the user types anything.
    #
    # Pattern:
    #   if "key" not in st.session_state:   ← runs only on first load
    #       st.session_state.key = value
    # ──────────────────────────────────────────────────────────────────────────

    # messages: list of {"role": "user"/"assistant", "content": "..."}
    # This IS the conversation history we send to Claude each time.
    if "messages" not in st.session_state:
        st.session_state.messages = []

    # system_prompt: the hidden instructions that shape Claude's persona
    # Users can edit this in the sidebar to create different expert bots
    if "system_prompt" not in st.session_state:
        st.session_state.system_prompt = DEFAULT_SYSTEM_PROMPT

    # ──────────────────────────────────────────────────────────────────────────
    # SIDEBAR
    # ──────────────────────────────────────────────────────────────────────────

    with st.sidebar:
        st.header("⚙️ Configuration")

        # ── System Prompt Editor ──────────────────────────────────────────────
        st.subheader("System Prompt")
        st.caption(
            "This is invisible to users. It tells Claude how to behave. "
            "Edit it to change the bot's expertise or personality."
        )

        # text_area lets the user edit the system prompt live
        edited_prompt = st.text_area(
            "Bot persona:",
            value=st.session_state.system_prompt,
            height=280,
            key="system_prompt_editor",
            help="Changes take effect on the next message",
        )

        # Only update if they actually changed it (avoids unnecessary reruns)
        if edited_prompt != st.session_state.system_prompt:
            st.session_state.system_prompt = edited_prompt
            st.success("✅ Persona updated — takes effect on next message")

        st.divider()

        # ── Conversation Stats ────────────────────────────────────────────────
        st.subheader("📊 Conversation Stats")

        msg_count = len(st.session_state.messages)
        st.metric("Messages in history", msg_count)

        # Rough token estimate: ~4 characters per token (industry rule of thumb)
        total_chars = sum(
            len(str(m.get("content", ""))) for m in st.session_state.messages
        )
        estimated_tokens = total_chars // 4
        st.metric("Estimated tokens", f"{estimated_tokens:,}")

        # Context window: Haiku supports 200K tokens
        # Show a visual progress bar to make this concrete
        context_pct = min(estimated_tokens / 200_000, 1.0)
        st.progress(context_pct, text=f"Context window: {context_pct:.1%} used")

        # Warn when approaching limits
        if estimated_tokens > 150_000:
            st.error("🚨 **Critical:** Very close to context limit. Clear chat soon.")
        elif estimated_tokens > 80_000:
            st.warning("⚠️ **Warning:** Conversation is getting long.")

        st.divider()

        # ── Clear Chat Button ─────────────────────────────────────────────────
        # This is a DESTRUCTIVE action — we use a secondary (less prominent)
        # button style to make users pause before clicking.
        if st.button(
            "🗑️ Clear Chat",
            type="secondary",
            use_container_width=True,
            help="Clears conversation history. Cannot be undone.",
        ):
            st.session_state.messages = []
            # st.rerun() forces an immediate rerun to refresh the display
            st.rerun()

        st.divider()

        # ── Info ──────────────────────────────────────────────────────────────
        st.caption(f"Model: {'**DEMO MODE**' if DEMO_MODE else f'`{MODEL}`'}")
        if not DEMO_MODE:
            st.caption(f"~$0.0005 per exchange (haiku pricing)")

    # ──────────────────────────────────────────────────────────────────────────
    # CHAT DISPLAY
    #
    # We loop through ALL messages in session_state and render them.
    # st.chat_message("user") renders a user bubble.
    # st.chat_message("assistant") renders an assistant bubble.
    #
    # This runs every rerun, so the full history is always visible.
    # ──────────────────────────────────────────────────────────────────────────

    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    # ──────────────────────────────────────────────────────────────────────────
    # CHAT INPUT & RESPONSE LOOP
    #
    # st.chat_input() renders the input box at the bottom.
    # The walrus operator (:=) assigns AND checks in one expression:
    #   if prompt := st.chat_input(...):
    # means "if the user submitted something, assign it to `prompt`"
    # ──────────────────────────────────────────────────────────────────────────

    if prompt := st.chat_input(
        "Ask an ITSM question… e.g. 'How do I escalate a P1?'"
    ):
        # ── Step 1: Store and show the user's message ─────────────────────────
        # We append to session_state FIRST so the message is stored even
        # if the API call fails. This prevents lost messages.
        st.session_state.messages.append({"role": "user", "content": prompt})

        with st.chat_message("user"):
            st.markdown(prompt)

        # ── Step 2: Get the assistant response ───────────────────────────────
        with st.chat_message("assistant"):
            with st.spinner("Thinking..."):

                if DEMO_MODE:
                    response_text = get_demo_response(prompt)
                else:
                    try:
                        # KEY MOMENT: we pass the FULL messages array.
                        # Claude sees the entire conversation, not just this message.
                        response_text = get_ai_response(
                            messages=st.session_state.messages,
                            system_prompt=st.session_state.system_prompt,
                        )
                    except Exception as e:
                        error_name = type(e).__name__
                        if "AuthenticationError" in error_name:
                            response_text = (
                                "❌ **Authentication Error**\n\n"
                                "Your API key is invalid or missing.\n\n"
                                "1. Check your `ANTHROPIC_API_KEY` in `.env`\n"
                                "2. Make sure the `.env` file is in the same folder as `app.py`\n"
                                "3. Restart with `streamlit run app.py`"
                            )
                        elif "RateLimitError" in error_name:
                            response_text = (
                                "⏳ **Rate Limited**\n\n"
                                "Too many requests. Wait a moment and try again."
                            )
                        else:
                            response_text = (
                                f"❌ **Error:** {str(e)}\n\n"
                                "Try refreshing the page or clearing the chat."
                            )

            st.markdown(response_text)

        # ── Step 3: Store the assistant's response ────────────────────────────
        # Now BOTH the user message and assistant response are in history.
        # The next time the user sends a message, Claude will see all of this.
        st.session_state.messages.append(
            {"role": "assistant", "content": response_text}
        )


# ──────────────────────────────────────────────────────────────────────────────
# ENTRY POINT
# ──────────────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    main()
