# Figma AI Wireframe Generation Prompts

## Flow 0: One-Tap Access Screen

**Figma Prompt:**
```
Create a mobile app home screen wireframe for a nursing cognitive rehearsal app. The screen should have:
- Large primary button saying "Need a quick response?" that takes up most of the screen width
- App title "Cognitive Rehearsal" at the top
- Small section showing "Recent scenarios" with 2-3 list items like "Interrupted during report"
- Simple settings and profile icons at bottom
- Clean, calming design with plenty of white space
- Button should be prominent and easy to tap in stress situations
- Design for psychological safety - no red colors or warning symbols
```

**Context for Stakeholders:**
This screen needs to provide access in under 2 seconds during stressful workplace situations. The large button and simple layout reduce cognitive load when nurses are experiencing workplace incivility.

---

## Flow 1: Scenario Selection Screen

**Figma Prompt:**
```
Create a mobile app scenario selection screen with:
- Header "What just happened?"
- 4-5 large, full-width button cards with emoji icons:
  - "💬 I was dismissed"
  - "✋ I was interrupted"
  - "😔 I feel undermined"
  - "😤 Someone was rude"
  - "Other situation..."
- Each card should be large enough for easy tapping (64px height minimum)
- Emotion-focused language, not clinical terms
- Calming color palette (blues/greens, no reds)
- Back button in top left
- Cards have subtle shadows and rounded corners
```

**Context for Stakeholders:**
Research shows emotion-based categorization matches how nurses experience and remember workplace incivility. The visual design emphasizes recognition over recall to reduce decision time during stress.

---

## Flow 2: Script Delivery Screen

**Figma Prompt:**
```
Create a mobile app script delivery screen showing:
- Header "Interrupted" with back arrow
- Text "✨ Here's what you can say:"
- Large card containing script: "I'd like to finish my thought—can I continue?"
- Button "💬 Practice Saying It" below the script
- Secondary card "More ways to say it" with arrow to expand
- Primary button "I'm ready to use it" at bottom
- Script text should be large and readable (18px)
- Cards have soft backgrounds and clear hierarchy
- Encouraging, supportive tone in all UI text
```

**Alternative Scripts Expansion:**
```
Create expansion screen showing script alternatives:
- Header "Different Approaches"
- Three script variant cards labeled:
  - "💪 More Direct: Please let me finish before we move on."
  - "🤝 Softer Approach: Can I add one more point before we move on?"
  - "🎯 Context-Aware: I may not have been clear—can I clarify my thought?"
- Each card has "Select This" button
- Back to main script option
- Visual hierarchy emphasizing choice without overwhelming
```

**Context for Stakeholders:**
Scripts are based on cognitive rehearsal research with proven effectiveness (effect size -0.40). The 10-18 word limit is research-validated for real-time use during workplace conflicts.

---

## Flow 3: Confidence Logging Screen

**Figma Prompt:**
```
Create a mobile app reflection screen with:
- Header "How did it feel?"
- Question "How confident did you feel using that response?"
- 5 emoji confidence scale: 😰 😐 😊 💪 🌟 (numbers 1-5 below)
- Large touch targets for each emoji
- Toggle switch "Share with my leader" (OFF by default)
- Small text "(helps improve support)"
- Optional text input "Quick note" with placeholder "It worked!"
- Large "Done" button at bottom
- Gentle, non-evaluative language throughout
- Privacy-focused design with clear consent controls
```

**Context for Stakeholders:**
The <5 second logging goal supports real-time use during clinical workflows. Privacy-first design with default-off sharing builds trust and ensures psychological safety per Just Culture principles.

---

## Flow 4: Leader Dashboard Screen

**Figma Prompt:**
```
Create a web dashboard for nursing leaders showing:
- Header "ICU Team Dashboard - Week of March 17-23"
- Three summary cards:
  - "📊 This Week: 23 interactions, Avg confidence: 3.2, 7 nurses active"
  - "🎯 Top Scenarios: 1. Interrupted (8), 2. Dismissed (6), 3. Undermined (4)"
  - "👥 Team Size: 12 nurses"
- Line graph showing "Confidence Trends" Mon-Fri with annotation "Dip on Thursday"
- Section "💬 Suggested Discussion Prompts" with 2-3 conversation starters
- Section "📋 Recommended Scripts for Group Practice"
- Buttons "Start Coaching Session" and "View Individual Insights"
- Professional healthcare design, easy to scan in under 5 minutes
```

**Individual Insights (Consent-Gated):**
```
Create dashboard section showing:
- Cards for nurses who opted to share: "Alex M. ✓ Sharing enabled, Confidence: 3.8"
- Prominent coaching guidelines reminder
- Clear indication of nurses in private mode
- Non-evaluative language focused on support
```

**Context for Stakeholders:**
Leader prep time under 5 minutes enables sustainable weekly coaching. Privacy controls and coaching focus (not evaluation) maintain trust and align with Just Culture healthcare principles.

---

## Design System Specifications for Figma

**Color Palette:**
- Primary Blue: #2563EB (trust, calm)
- Success Green: #10B981 (positive reinforcement)
- Neutral Gray: #6B7280 (secondary text)
- Light Gray: #F3F4F6 (backgrounds)
- White: #FFFFFF (cards, main content)

**Typography:**
- Headers: 24px Bold
- Body: 16px Regular (scripts must be readable under stress)
- Captions: 14px Regular

**Component Standards:**
- Minimum touch targets: 44px × 44px
- Card padding: 16px
- Button height: 48px (primary), 40px (secondary)
- Border radius: 8px
- Shadow: subtle (0 2px 4px rgba(0,0,0,0.1))

**Interaction Principles:**
- Maximum 2-3 taps per action
- Immediate visual feedback
- Error states avoided (all inputs valid)
- Offline-first visual indicators

---

## Stakeholder Review Focus Areas

1. **Flow Efficiency**: Can stakeholders complete each flow smoothly?
2. **Language Tone**: Does the app feel supportive rather than clinical?
3. **Privacy Trust**: Are privacy controls clear and trustworthy?
4. **Stress Usability**: Would this work during actual workplace conflict?
5. **Leader Value**: Does the dashboard provide actionable coaching insights?

Each wireframe should demonstrate these principles while enabling stakeholder feedback on core functionality before visual design begins.