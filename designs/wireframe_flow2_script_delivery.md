# Flow 2: Multi-Tone Script Delivery Wireframe

**Goal**: <10 seconds to usable response, evidence-based script variants

## Screen: Script Display (Primary)

```
┌─────────────────────────────────┐
│ ← Back      Interrupted         │
│                                 │
│ ✨ Here's what you can say:     │
│                                 │
│ ┌─────────────────────────────┐ │
│ │ "I'd like to finish my      │ │
│ │  thought—can I continue?"   │ │
│ │                             │ │
│ │  [💬 Practice Saying It]    │ │
│ └─────────────────────────────┘ │
│                                 │
│ ┌─────────────────────────────┐ │
│ │     More ways to say it     │ │
│ │         [Tap to see] ─────────┤ → Alternatives
│ └─────────────────────────────┘ │
│                                 │
│ ┌─────────────────────────────┐ │
│ │     I'm ready to use it     │ │
│ │         [Continue] ─────────┤ → Quick Log
│ └─────────────────────────────┘ │
└─────────────────────────────────┘
```

## Screen: Alternative Scripts (Expandable)

```
┌─────────────────────────────────┐
│ ← Back      Different Approaches │
│                                 │
│ 💪 More Direct:                 │
│ ┌─────────────────────────────┐ │
│ │ "Please let me finish       │ │
│ │  before we move on."        │ │
│ │  [Select This]              │ │
│ └─────────────────────────────┘ │
│                                 │
│ 🤝 Softer Approach:             │
│ ┌─────────────────────────────┐ │
│ │ "Can I add one more point   │ │
│ │  before we move on?"        │ │
│ │  [Select This]              │ │
│ └─────────────────────────────┘ │
│                                 │
│ 🎯 Context-Aware:               │
│ ┌─────────────────────────────┐ │
│ │ "I may not have been clear— │ │
│ │  can I clarify my thought?" │ │
│ │  [Select This]              │ │
│ └─────────────────────────────┘ │
│                                 │
│ [Back to Main Script]           │
└─────────────────────────────────┘
```

## Key Design Elements

### Primary Script (Evidence-Based)
- **Length**: 10-18 words maximum (research requirement)
- **Structure**: Acknowledge + Assert pattern
- **Font**: 18px, Medium weight (readable under stress)
- **Background**: Light card with subtle border
- **Tone**: Adaptive/balanced (default choice)

### Practice Button
- **Purpose**: Cognitive rehearsal reinforcement
- **Action**: Vibration + visual cue for 3 seconds
- **Text**: "Practice Saying It" (encouraging language)
- **Style**: Secondary button, 48px height

### Alternative Scripts Access
- **Design**: Expandable section (reduce cognitive load)
- **Pattern**: Three tone variants as per spec
- **Selection**: Replaces primary script when chosen
- **Return**: Easy navigation back to main view

### Script Framework (Per Research)

#### Tone 1: Direct & Assertive
- **Use case**: Peers, repeated behavior, confident users
- **Pattern**: Clear boundary setting
- **Example**: "Please let me finish before we move on."

#### Tone 2: Soft & Diplomatic
- **Use case**: Early confidence, sensitive dynamics
- **Pattern**: Polite request format
- **Example**: "Can I add one more point before we move on?"

#### Tone 3: Adaptive/Context-Aware
- **Use case**: Most situations, hierarchy-aware
- **Pattern**: Acknowledge + clarify approach
- **Example**: "I may not have been clear—can I clarify my thought?"

### Continue Button
- **Purpose**: Progress to logging without additional friction
- **Style**: Primary button, full-width
- **Text**: "I'm ready to use it" (confidence-building)

## Design Rationale
- **Single script first**: Prevents overwhelm in stress situations
- **Practice component**: Reinforces cognitive rehearsal method
- **Optional alternatives**: Supports different personality types
- **Quick escape**: "Continue" allows fast progression
- **Evidence-based scripts**: All follow 10-18 word research guideline

## Technical Notes
- Cache selected script preference for user personalization
- Track which tone variants are most selected
- Practice button provides haptic feedback if available
- Scripts optimized for speaking aloud (tested for pronunciation)