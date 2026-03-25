# Flow 1: Emotion-Driven Scenario Selection Wireframe

**Goal**: Recognition over recall, <10 seconds to script

## Screen: "What just happened?"

```
┌─────────────────────────────────┐
│ ← Back    What just happened?   │
│                                 │
│ ┌─────────────────────────────┐ │
│ │     💬 I was dismissed      │ │
│ │                             │ │
│ └─────────────────────────────┘ │
│                                 │
│ ┌─────────────────────────────┐ │
│ │   ✋ I was interrupted       │ │
│ │                             │ │
│ └─────────────────────────────┘ │
│                                 │
│ ┌─────────────────────────────┐ │
│ │   😔 I feel undermined      │ │
│ │                             │ │
│ └─────────────────────────────┘ │
│                                 │
│ ┌─────────────────────────────┐ │
│ │   😤 Someone was rude       │ │
│ │                             │ │
│ └─────────────────────────────┘ │
│                                 │
│ ┌─────────────────────────────┐ │
│ │      Other situation...     │ │
│ └─────────────────────────────┘ │
└─────────────────────────────────┘
```

## Key Design Elements

### Scenario Buttons
- **Size**: Full-width, 64px height, 12px margin between
- **Color**: Light Gray (#F3F4F6) background, dark text
- **Icons**: Simple emoji for quick recognition
- **Text**: Emotion/situation focused (not technical)
- **Tap**: Immediate navigation to script delivery

### Content Strategy (Evidence-Based)
- **Language**: Emotion-first ("I feel" vs "Someone did")
- **Categories**: Based on research frequency patterns
- **Order**: Most common scenarios at top
- **Limit**: 4-5 options max (cognitive load research)

### Optional Refinement (Secondary Screen)
```
┌─────────────────────────────────┐
│ ← Back      Who was involved?   │
│                                 │
│ ┌─────────────────────────────┐ │
│ │        👥 A peer            │ │
│ └─────────────────────────────┘ │
│                                 │
│ ┌─────────────────────────────┐ │
│ │     👩‍⚕️ A senior nurse      │ │
│ └─────────────────────────────┘ │
│                                 │
│ ┌─────────────────────────────┐ │
│ │     🩺 A provider           │ │
│ └─────────────────────────────┘ │
│                                 │
│ [Skip - Show all responses]     │
└─────────────────────────────────┘
```

## Design Rationale
- **Emotion-based categorization**: Matches stress response patterns
- **Large touch targets**: Stress-friendly interaction
- **No scrolling**: All options visible immediately
- **Skip option**: Don't force categorization
- **Visual hierarchy**: Icons + clear text for fast recognition

## Technical Notes
- Cache scenario data offline
- Track selection patterns for personalization
- Optional refinement only if it improves script relevance