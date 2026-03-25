# SPEC-1-Nurse Cognitive Rehearsal App

## Background

New graduate registered nurses experience a critical transition period during orientation and residency where they are highly vulnerable to workplace incivility, lateral violence, and bullying. These experiences negatively impact self-efficacy, job satisfaction, and retention, contributing to workforce instability and patient safety risks.

Evidence-based interventions such as cognitive rehearsal training—where individuals learn and mentally practice scripted responses to uncivil behaviors—have demonstrated effectiveness in reducing bullying-related outcomes. However, traditional delivery methods (e.g., workshops and simulations) are not accessible during real-time clinical workflows.

This system is a lightweight, closed mobile application designed to operationalize Just Culture principles by enabling real-time cognitive rehearsal, leader-supported coaching, and psychologically safe reflection.

---

## Requirements

### MUST HAVE
- Real-time cognitive rehearsal (≤30 sec interaction)
- Closed-system authentication (unit-based)
- Leader-guided coaching (weekly interaction model)
- Optional nurse opt-in data sharing
- Lightweight interaction logging (tags + confidence)
- Offline-first functionality
- Privacy-first (non-punitive, no formal reporting)

### SHOULD HAVE
- Leader dashboard (aggregated + limited per-nurse insights)
- Scenario library (standard + configurable)
- Reflection prompts

### COULD HAVE
- Nudging system
- Culture trend snapshots

### WON’T HAVE
- Formal incident reporting
- Peer social features
- HR integration

---

## Method

### Architecture Overview (Hybrid Option 1 + 2 with Guided Coaching)

- Default: private nurse usage
- Optional: opt-in sharing to leader
- Leader conducts **structured weekly coaching sessions** using app-generated insights

```plantuml
@startuml
actor Nurse
actor Leader

rectangle MobileApp {
  Nurse -> "Scenario Engine"
  Nurse -> "Quick Log"
  Nurse -> "Reflection"
}

rectangle Backend {
  "Auth Service"
  "Scenario Service"
  "Logging Service"
  "Consent Service"
  "Aggregation Engine"
  "Coaching Engine"
}

rectangle LeaderDashboard {
  Leader -> "Unit Insights"
  Leader -> "Nurse Insights (Opt-in)"
  Leader -> "Coaching Session View"
}

MobileApp --> Backend
LeaderDashboard --> Backend
@enduml
```

---

### 🔑 NEW: Guided Weekly Coaching Workflow (Recommended)

To maximize the value of in-person touchpoints while preserving trust, the system will support a **lightweight, leader-driven coaching workflow** (not rigid, but structured enough to guide meaningful conversations).

#### Weekly Coaching Flow

1. **Pre-Session (Leader Prep – 5 min)**
   - View unit-level insights:
     - Top 3 scenario types (e.g., "dismissive behavior")
     - Confidence trends (avg + dips)
   - Optional: view **opt-in nurse summaries** (no raw notes, only patterns)

2. **Session (In-Person Touchpoint)**
   Leader uses app as a **conversation guide (not a reporting tool):**

   - Start with **unit-level normalization**:
     - “Many of you experienced X this week…”
   - Invite voluntary sharing (no forced disclosure)
   - Discuss 1–2 key scenarios
   - Review suggested scripts together
   - Reinforce psychological safety + Just Culture principles

3. **Post-Session (Optional Leader Action)**
   - Assign “focus scenario of the week”
   - Send encouragement or reinforcement via app

---

### Why This Approach Works

- **Maintains trust** (no forced visibility, no punitive framing)
- Enables **pattern recognition without surveillance**
- Aligns with Just Culture:
  - Learning over blaming
  - Shared accountability
  - Open dialogue
- Makes leader role **active but not burdensome**

---

### Core Components

#### 1. Scenario Engine
- Predefined workplace scenarios
- Scripted responses
- Indexed by tags (e.g., "dismissive", "interrupting")

#### 🔑 NEW: Script Framework (Multi-Tone Cognitive Rehearsal)

Each scenario includes **3 tone variants** to support different personalities, hierarchies, and comfort levels.

##### Tone 1: Direct & Assertive
- Clear, confident, boundary-setting
- Best for: peers, repeated behavior, confident users

Example:
- “I’d like to finish my thought before we move on.”

---

##### Tone 2: Soft & Diplomatic
- Polite, indirect, low confrontation
- Best for: early-stage confidence, sensitive dynamics, power gradients

Example:
- “Can I add one more point before we move on?”

---

##### Tone 3: Adaptive / Context-Aware
- Blends assertiveness with situational awareness
- Adjusts for hierarchy (peer vs senior)
- Best for: most real-world cases

Example:
- “I may not have been clear—can I clarify my thought?”

---

##### Script Design Rules
- Length: **1–2 short sentences (10–18 words)**
- Must be:
  - Speakable in real-time
  - Emotionally neutral (non-escalating)
  - Easy to recall under stress

- Structure pattern:
  1. Acknowledge / bridge
  2. Assert need or intent

Example template:
- “I hear you—[bridge], but I’d like to [assertion].”

---

##### UI Presentation
- Show **1 default (adaptive)** script first
- Allow toggle:
  - “More direct”
  - “Softer approach”

✔ Prevents overwhelm while supporting flexibility

---

#### 2. Quick Log System
- Fields:
  - scenario_tag (enum)
  - confidence_score (1–5)
  - timestamp
  - optional note (short text)

#### 3. Consent System
- Nurse controls visibility:
  - private
  - shared with leader

#### 4. Leader Dashboard
- Aggregated trends (default)
- Per-nurse insights (opt-in only):
  - scenario frequency
  - confidence trends

#### 5. Coaching Engine (NEW)
- Generates:
  - weekly summaries
  - top scenarios
  - confidence trends
  - **suggested discussion prompts** (e.g., “Many nurses experienced X—how did it feel in the moment?”)
  - **recommended scripts for group review and rehearsal**

- Output designed for **leader-led in-person sessions**, not automated delivery

---

### Database Schema (MVP) (MVP)

#### Users
- id (UUID)
- role (nurse | leader)
- unit_id

#### Scenarios
- id
- title
- tag
- script_text

#### Logs
- id
- user_id
- scenario_tag
- confidence_score
- note
- is_shared (boolean)
- created_at

#### Units
- id
- leader_id

---

### Key Algorithm: Scenario Recommendation

Input:
- recent logs
- low confidence patterns

Output:
- suggested scenarios

Pseudo:
```
if confidence_score < threshold:
  recommend scenario_tag
rank by frequency + recency
```

---

## Implementation

### Focus: Prototype for Design Validation (NOT full production)

At this stage, implementation should prioritize **usability validation, leader buy-in, and workflow testing**, not infrastructure completeness.

---

### 1. Prototype Strategy

Build a **high-fidelity prototype + lightweight functional backend**:

#### Option A (Fastest – Recommended for Discovery)
- Mobile UI: React Native (Expo)
- Backend: Firebase (Firestore)
- Dashboard: Simple web app (Next.js)

#### Option B (More Control)
- Mobile: Flutter
- Backend: Node.js + lightweight API
- Dashboard: React web app

👉 Recommendation: **Option A** for speed and iteration

---

### 2. Key Flows to Implement First (Critical for Buy-in)

#### Flow 0: One-Tap Access (Entry Point)
- Provide **home screen widget / app shortcut**:
  - “Need a quick response?”
- Launches directly into **context selection screen** (skip home screen)

✔ Goal: **<2 seconds to first interaction**

---

#### Flow 1: In-the-Moment Guided Selection (Emotion/Context Driven)

Screen: “What just happened?”
- Large, tappable options (no scrolling preferred):
  - “I was dismissed”
  - “I was interrupted”
  - “I feel undermined”
  - “Someone was rude”
  - “Other”

Optional secondary refinement (1 tap max):
- “By peer” / “By senior nurse” / “By provider”

✔ Goal: **recognition, not recall** (no searching)

---

#### Flow 2: Instant Script Delivery

Screen: Script View
- Shows:
  - 1 primary response (bold, short)
  - 1–2 alternative responses (expandable)

Example structure:
- Primary: “I’d like to finish my thought—can I continue?”
- Alt: “Can we come back to that after I explain?”

Actions:
- “Practice silently” (quick rehearse cue)
- “Got it” → proceed to log

✔ Goal: **<10 seconds to usable response**

---

#### Flow 3: Frictionless Logging (Invisible Data Capture)

Screen: Quick Reflection
- “How confident did you feel?” (1–5 tap scale)
- Optional toggle:
  - “Share with my leader” (default OFF)

NO typing required

✔ Goal: **<5 seconds total**

---

#### Flow 4: Leader Weekly Prep View

Leader sees:
- Top 3 scenarios this week
- Confidence trend (simple graph)
- Suggested prompts
- Recommended scripts

✔ Goal: **<5 min prep time**

---

#### Flow 5: Coaching Session Support (In-Person)

App acts as:
- Reference tool (not driver)
- Displays:
  - prompts
  - scripts

✔ Goal: enhance conversation, not replace it

---

### 3. UX Design Principles (CRITICAL) (CRITICAL)

#### 1. Psychological Safety First
- No red flags, warnings, or “reporting” language
- Use tone:
  - “Reflect” not “Report”
  - “Support” not “Track”

#### 2. Speed Over Completeness
- Every action ≤ 2–3 taps
- No long forms

#### 3. Invisible Data Collection
- Logging feels like self-reflection, not data entry

#### 4. Leader = Coach, Not Evaluator
- No performance language
- No scoring nurses

---

### 4. Prototype Data Model (Simplified)

Use minimal schema for speed:

- users
- scenarios
- logs

Skip:
- complex permissions
- audit trails
- integrations

---

### 5. What to Test During Discovery

#### With Nurses
- Do they feel safe using it?
- Do they use it during real shifts?
- Does it help them respond in the moment?

#### With Leaders
- Does it make weekly sessions easier?
- Do insights feel actionable?
- Does it improve conversation quality?

---

### 6. Success Criteria for Buy-in

You are NOT measuring technical success yet.

You are validating:
- “This feels safe to use”
- “This actually helps in the moment”
- “This improves our weekly conversations”

---

## Milestones

### Phase 1: Prototype Build (Weeks 1–3)
- Build high-fidelity mobile prototype
- Implement core flows:
  - One-tap access
  - Scenario selection
  - Script delivery
  - Quick logging
- Build basic leader dashboard (insights + prompts + scripts)

---

### Phase 2: Internal Testing (Week 4)
- Test with small group (non-pilot users)
- Validate:
  - Usability (≤30 sec interactions)
  - Clarity of scripts
  - Psychological safety perception

- Iterate quickly on UX + wording

---

### Phase 3: Pilot Launch (Weeks 5–10)

**Scope:**
- 1 nursing unit
- New graduate nurses + assigned nurse leader/coach

**Duration:**
- 6–8 weeks

**Activities:**
- Nurses use app during shifts (optional, encouraged)
- Weekly leader-led coaching sessions using app insights
- Leaders prepare using dashboard (<5 min prep)

---

### Phase 4: Mid-Pilot Checkpoint (Week 7–8)
- Gather early feedback:
  - Nurse comfort using app
  - Leader experience running sessions
- Identify:
  - friction points
  - underused features

---

### Phase 5: Post-Pilot Evaluation (Weeks 11–12)
- Conduct structured feedback sessions:
  - Nurse focus group
  - Leader debrief

- Analyze:
  - usage patterns
  - confidence trends
  - qualitative impact on conversations

- Refine product direction before scaling

---

## Gathering Results

### Success Metrics (Discovery Phase)

#### 1. Adoption & Usage
- % of nurses using app weekly
- Frequency of in-the-moment use

#### 2. Psychological Safety Indicators
- Self-reported comfort using app
- Willingness to share (opt-in rates)

#### 3. Confidence Trends
- Change in average confidence scores over time
- Reduction in low-confidence events

#### 4. Leader Effectiveness
- Leader-reported ease of session prep
- Quality of weekly discussions

#### 5. Qualitative Outcomes (MOST IMPORTANT)
- “This helped me respond in the moment”
- “I feel more supported on my unit”
- “Our conversations are more open and useful”

---

### What Defines Success

The pilot is successful if:
- Nurses **feel safe using the tool**
- Leaders **find it enhances—not burdens—their role**
- Weekly conversations become **more meaningful and structured**
- There is **observable improvement in confidence and communication behaviors**

---

### Post-Pilot Decision Points

- Scale to additional units?
- Adjust leader visibility model?
- Expand scenario library?
- Introduce deeper integrations?

---

- Adoption rate
- Frequency of use
- Confidence score improvement
- Nurse retention feedback
- Leader qualitative feedback

---

## Need Professional Help in Developing Your Architecture?

Please contact me at https://sammuti.com :)

