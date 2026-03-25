# Interactive Prototype Flow Documentation

## Prototype Connection Map for Figma

### Core User Journey Prototype Links

```
[Home Screen]
    ↓ (Tap "Need a quick response?")
[Scenario Selection]
    ↓ (Tap any scenario, e.g., "I was interrupted")
[Script Delivery]
    ↓ (Optional: "More ways to say it")
    ↓ (Tap "I'm ready to use it")
[Confidence Logging]
    ↓ (Select confidence level + Done)
[Completion Screen]
    ↓ (Return to Home or Exit)
```

### Alternative Flow Branches

**Practice Branch:**
```
[Script Delivery]
    ↓ (Tap "💬 Practice Saying It")
[Practice Mode - 3 second haptic/visual cue]
    ↓ (Auto-return)
[Script Delivery]
    ↓ (Continue to logging)
```

**Alternative Scripts Branch:**
```
[Script Delivery]
    ↓ (Tap "More ways to say it")
[Script Alternatives]
    ↓ (Tap "Select This" on any variant)
[Script Delivery - Updated]
    ↓ (Continue to logging)
```

**Privacy Sharing Branch:**
```
[Confidence Logging]
    ↓ (Toggle "Share with leader" ON)
[Sharing Confirmation]
    ↓ (Tap "Done")
[Completion with Sharing Enabled]
```

---

## Stakeholder Demo Script for Interactive Prototype

### Introduction Slide (Frame 1 in Prototype)
**Content to Include:**
```
"Nurse Cognitive Rehearsal App - Interactive Demo

Context: This prototype demonstrates evidence-based cognitive rehearsal
for reducing workplace bullying among nurses.

Research Foundation:
• Proven effectiveness: -0.40 effect size reduction in bullying
• Real-time intervention during clinical workflows
• Privacy-first design supporting psychological safety

Demo Instructions:
• Click through the screens as a nurse would during a workplace incident
• Focus on: speed, clarity, and psychological safety
• Total interaction time: <30 seconds from incident to logging"
```

### Scenario Setup Slide (Frame 2)
**Content to Include:**
```
"Demo Scenario: You're a new graduate nurse giving report when
a senior colleague interrupts and dismisses your input.

Experience the app as you would in this real situation:
• You have 30 seconds before returning to patient care
• You're feeling stressed and need quick support
• You want to respond professionally but need guidance

Click 'Start Demo' to begin the interaction."
```

### Guided Interaction Points

**Home Screen (Frame 3):**
- **Stakeholder Focus**: "Notice the large, stress-friendly button design"
- **Demo Action**: Click "Need a quick response?"
- **Timing Note**: "Goal: <2 seconds to reach help"

**Scenario Selection (Frame 4):**
- **Stakeholder Focus**: "Emotion-based language matches stress response"
- **Demo Action**: Click "I was interrupted"
- **Research Note**: "Recognition vs recall reduces cognitive load"

**Script Delivery (Frame 5):**
- **Stakeholder Focus**: "Research-validated 10-18 word scripts"
- **Demo Actions**:
  1. Show primary script
  2. Click "More ways to say it" → Show alternatives
  3. Click "Practice Saying It" → Show rehearsal mode
  4. Click "I'm ready to use it"
- **Evidence Note**: "Cognitive rehearsal proven effective in multiple studies"

**Confidence Logging (Frame 6):**
- **Stakeholder Focus**: "Privacy-first design with granular consent"
- **Demo Actions**:
  1. Select confidence level (emoji scale)
  2. Show privacy toggle (default OFF)
  3. Optional note field
  4. Click "Done"
- **Timing Note**: "Total logging time: <5 seconds"

**Completion (Frame 7):**
- **Stakeholder Focus**: "Non-evaluative completion, return to clinical work"
- **Research Impact**: "Immediate return to patient care with increased confidence"

---

## Leader Dashboard Demo Flow

### Weekly Prep Dashboard (Separate Prototype)
**Demo Script:**
```
"Leader Weekly Coaching Prep - 5 Minute Demo

Context: You're a nursing unit leader preparing for weekly team huddle.
The app has aggregated opt-in data from your team.

Demo the 5-minute prep experience:"
```

**Dashboard Elements to Highlight:**
1. **Weekly Summary Cards** - "Scannable insights, no complex analytics"
2. **Confidence Trends Graph** - "Pattern recognition, not individual tracking"
3. **Discussion Prompts** - "Auto-generated conversation starters"
4. **Script Recommendations** - "Ready-to-use team practice scripts"
5. **Individual Insights (Consent-Only)** - "Privacy-controlled, coaching-focused"

---

## Prototype Interaction Specifications for Figma

### Animation and Transition Settings
- **Screen Transitions**: 300ms ease-out
- **Button Hover States**: Subtle scale (1.02x) + shadow increase
- **Loading States**: 2-second maximum for any interaction
- **Success Feedback**: Green checkmark + brief vibration indicator

### Interactive Hotspots
- **All Primary Buttons**: Full button area clickable
- **Emoji Scale**: Each emoji individually clickable
- **Toggle Switches**: Animated state change
- **Back Navigation**: Consistent top-left placement

### Prototype Testing Checklist
- [ ] **Speed Test**: Can complete full flow in <30 seconds?
- [ ] **Clarity Test**: Are all interactions intuitive without explanation?
- [ ] **Trust Test**: Does privacy control feel secure and clear?
- [ ] **Stress Test**: Would this work during actual workplace conflict?
- [ ] **Value Test**: Do stakeholders see clear benefit to nurses/leaders?

### Stakeholder Feedback Collection Points

**After Home Screen Demo:**
> "Does this feel accessible during a stressful situation?"

**After Scenario Selection:**
> "Do these scenarios match real workplace experiences?"

**After Script Delivery:**
> "Are these responses you would feel comfortable using?"

**After Privacy Controls:**
> "Does this privacy approach build trust with nursing staff?"

**After Leader Dashboard:**
> "Would this help you support your team more effectively?"

### Success Metrics for Prototype Demo
- **Stakeholder Engagement**: Active clicking vs passive observation
- **Feedback Quality**: Functional suggestions vs aesthetic comments
- **Approval Confidence**: Clear next steps vs requests for major changes
- **Buy-in Indicators**: Questions about implementation vs concerns about concept

---

## Prototype Export and Sharing Configuration

### Figma Prototype Settings
- **Device**: Mobile (375px width for nurse app, Desktop for leader dashboard)
- **Background**: White
- **Navigation**: Hotspot hints enabled for stakeholder clarity
- **Overflow Scrolling**: Disabled (all content fits in viewport)
- **Fixed Elements**: Navigation headers stay in place

### Sharing Link Configuration
- **Access Level**: "Anyone with link can view"
- **Comments**: Enabled for stakeholder feedback
- **Password Protection**: Optional based on organizational requirements
- **Expiration**: Set appropriate timeline for review process

### Presentation Integration
- **Embed Code**: Generate for presentation slides
- **Fullscreen Mode**: Enable for workshop demonstrations
- **Mobile Preview**: QR code for stakeholder phone testing
- **Version Control**: Clear prototype naming for iteration tracking