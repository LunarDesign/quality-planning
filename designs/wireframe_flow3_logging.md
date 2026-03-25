# Flow 3: Frictionless Logging Wireframe

**Goal**: <5 seconds total, invisible data collection

## Screen: Quick Reflection

```
┌─────────────────────────────────┐
│ ← Back      How did it feel?    │
│                                 │
│ How confident did you feel      │
│ using that response?            │
│                                 │
│ ┌─────────────────────────────┐ │
│ │  😰   😐   😊   💪   🌟    │ │
│ │   1    2    3    4    5     │ │
│ │                             │ │
│ │ [    Tap your feeling    ]  │ │
│ └─────────────────────────────┘ │
│                                 │
│ ┌─────────────────────────────┐ │
│ │ ✓ Share with my leader      │ │ ← Toggle (OFF by default)
│ │   (helps improve support)   │ │
│ └─────────────────────────────┘ │
│                                 │
│ Optional quick note:            │
│ ┌─────────────────────────────┐ │
│ │ "It worked!" or leave blank │ │
│ │                             │ │
│ └─────────────────────────────┘ │
│                                 │
│ ┌─────────────────────────────┐ │
│ │         [Done] ─────────────┤ → Exit or Home
│ └─────────────────────────────┘ │
└─────────────────────────────────┘
```

## Alternative: Ultra-Fast Version (Research Priority)

```
┌─────────────────────────────────┐
│        Quick Check-in           │
│                                 │
│ ┌─────────────────────────────┐ │
│ │ That felt:                  │ │
│ │                             │ │
│ │ 😰────😐────😊────💪────🌟   │ │
│ │  1    2    3    4    5      │ │
│ │                             │ │
│ └─────────────────────────────┘ │
│                                 │
│ [✓ Done] [Share with leader]    │ ← Two-tap completion
│                                 │
└─────────────────────────────────┘
```

## Key Design Elements

### Confidence Scale (Primary Interface)
- **Visual**: Emoji + number scale (1-5)
- **Interaction**: Single tap selection
- **Size**: Large touch targets (48px minimum)
- **Language**: "How did it feel?" (emotional, not evaluative)

### Privacy Control (Critical)
- **Default**: OFF (privacy-first principle)
- **Toggle**: Clear visual state indicator
- **Language**: "Share with my leader" + benefit explanation
- **Position**: After confidence rating (reduce pressure)

### Optional Note Field
- **Constraint**: 50 characters maximum
- **Placeholder**: Encouraging example ("It worked!")
- **Behavior**: Auto-saves, optional skip
- **Purpose**: Qualitative context for trends

### Completion Options
- **Primary**: [Done] - logs and exits
- **Secondary**: [Share with leader] - additional consent step
- **Timing**: <5 seconds total interaction time

## Design Rationale

### Psychological Safety Implementation
- **No evaluation language** ("confident" vs "performance")
- **Emotion-focused scale** (how it felt vs how well it worked)
- **Privacy by default** (opt-in sharing only)
- **Optional everything** (except confidence rating)

### Data Collection Strategy
- **Invisible logging**: Feels like self-reflection
- **Minimal required fields**: Only confidence score
- **Contextual consent**: Clear benefit for sharing
- **Immediate completion**: No forced additional steps

### Research Alignment
- **<5 second goal**: Ultra-fast version supports research requirement
- **Cognitive rehearsal reinforcement**: Reflection strengthens learning
- **Leader coaching prep**: Optional sharing enables weekly sessions
- **Trend detection**: Simple scale enables pattern recognition

## Technical Implementation Notes

### Data Schema (Minimal)
```json
{
  "scenario_tag": "interrupted",
  "confidence_score": 4,
  "note": "It worked!",
  "is_shared": false,
  "timestamp": "2025-03-25T14:30:00Z"
}
```

### UX Behavior
- Auto-saves on confidence selection
- Note field optional (skip with Done)
- Sharing toggle updates data retroactively
- No form validation errors (all inputs valid)

### Success Metrics
- Time to completion <5 seconds
- Completion rate >90%
- Optional sharing rate >30% (indicates trust)
- Note completion rate (engagement indicator)