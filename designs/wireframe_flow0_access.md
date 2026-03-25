# Flow 0: One-Tap Access Wireframe

**Goal**: <2 seconds to first interaction

## Screen: App Launch (Home Screen Widget)

```
┌─────────────────────────────────┐
│ [App Icon] Cognitive Rehearsal  │
│                                 │
│ ┌─────────────────────────────┐ │
│ │  🎯 Need a quick response?  │ │
│ │                             │ │
│ │      [TAP TO START] ────────┼─┤ → Scenario Selection
│ │                             │ │
│ └─────────────────────────────┘ │
│                                 │
│ Recent scenarios:               │
│ • Interrupted during report     │
│ • Dismissed by colleague        │
│                                 │
│ [Settings] [Profile]            │
└─────────────────────────────────┘
```

## Key Design Elements

### Primary CTA Button
- **Size**: Full-width, 60px height
- **Color**: Primary Blue (#2563EB)
- **Text**: "Need a quick response?" (16px, Medium)
- **Action**: Direct to scenario selection (skip navigation)

### Recent Scenarios (Quick Access)
- **Layout**: List, 2-3 most recent
- **Tap Target**: Full row, 48px height
- **Text**: Scenario description (14px, Regular)
- **Action**: Skip to script for that scenario type

### Design Rationale
- **No navigation menu**: Direct access reduces friction
- **Large primary button**: Stress-friendly interaction
- **Recent shortcuts**: Faster access for repeated scenarios
- **Minimal chrome**: Focus on immediate action

## Technical Notes
- Widget should cache recent scenarios offline
- Button leads directly to context selection (no intermediate screens)
- Recent scenarios limited to 3 items for cognitive load