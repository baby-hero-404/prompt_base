# Stitch Prompt Generator (7-phase workflow)

Use when the user wants copy-ready prompts for Stitch (an external UI design tool). It replaces the retired Stitch prompt skill. The phases map to the 7-step workflow in `SKILL.md`: Phases 1-2 are Research and Information Architecture, Phase 3 is Visual Design, Phases 4-6 are Wireframe/Responsive layout, Phase 7 is Iteration. Run the design read and dials from `brief-and-dials.md` first and reuse the tokens in Phase 3.

Do not send API keys, private data, or real customer content in prompts.

> Generate production-grade, copy-ready prompts for Stitch following a battle-tested 7-phase workflow. Turns vague "build me an app" requests into structured, phase-separated prompts that keep Stitch consistent and design-drift-free.

## Core Principle

**Never mix Structure, Design, Interaction, and Refinement in a single prompt.** Each phase prompt serves exactly one purpose:
- **Phase 1: Structure** — What screens the app has (Context Preamble).
- **Phase 2: Flow** — Information Architecture & User Flow.
- **Phase 3: Design System** — Visual foundation (Colors, Typography, Components).
- **Phase 4: Screen Generation** — Batched screens (3-5 per prompt) referencing Design System.
- **Phase 5: Interaction** — Wire screens into a clickable prototype.
- **Phase 6: State Coverage** — Non-happy paths (Loading, Empty, Error).
- **Phase 7: Iteration** — Targeted refinements with guardrails.

Templates for all phases live in the templates below.

---

## 1. Input Collection (Interactive)

Before generating any prompt, collect the following from the user. Ask questions **one at a time** using the `ask_question` tool.

### Minimum Viable Inputs
- **App Name**: Short and memorable.
- **One-line Description**: What the app does in $\le 15$ words.
- **Core Screens** (5-10): The screens that exist.
- **Industry & Platform**: E.g., Fintech, Education, Health on Flutter / React / Next.js.
- **Design Vibe**: Pick 2-3 (Modern, Minimal, Friendly, Premium, Dark, etc.).

If the user provides multiple inputs or says "use defaults", infer reasonable values and proceed.

---

## 2. Execution Pipeline

1. **Phase 1: Requirement Preamble** — Establish product baseline context.
2. **Phase 2: IA & User Flow** — Output complete screen map without UI.
3. **Phase 3: Design System** — Lock in palette, typography scale, component library, and spacing tokens.
4. **Phase 4: Batched Screens** — 3-5 screens per batch to prevent design drift.
5. **Phase 5: Interactive Prototype** — Connect navigation, tabs, and back paths without modifying UI.
6. **Phase 6: States** — Loading skeleton, Empty with CTA, Error with retry.
7. **Phase 7: Refinement** — Isolate screen, specify issue, keep constraints intact.

For exact prompt templates and copy-ready markdown formatting, consult the templates below.

---

## 3. Output Format

Deliver each phase prompt as a markdown artifact:
- **Purpose**: 2-3 sentence explanation of the phase's goal.
- **Prompt**: Copy-ready inside a fenced code block with user data pre-filled.
- **Checklist**: 3-4 concrete verification checks in Stitch before continuing to the next phase.

---

## 4. Anti-Patterns

| ❌ Don't | ✅ Do Instead |
|---|---|
| Generate all 7 phases in one dump | Generate one phase, wait for confirmation, then next |
| Mix structure + design in same prompt | Separate: flow first, then visual |
| Say "Generate 15 screens" | Batch: 3-5 screens per prompt |
| Skip empty/error/loading states | Phase 6 covers non-happy paths |
| Change design system mid-project | Lock in Phase 3, reference in every subsequent phase |

---

## Phase Templates

### Stitch Prompt Generator — Phase Templates

### Phase 1 — Requirement & Context Preamble

**Purpose:** Set the baseline context. Stitch remembers this across subsequent prompts.

**Prompt Template:**

```
I'm designing a {platform} app called {app_name}.

About the app:
- Description: {description}
- Target users: {target_users}
- Key goals:
{for each goal}
  * {goal}
{end}

Core Features:
{for each feature}
- {feature}
{end}

Platform: {platform}
Industry: {industry}

Keep this context in mind for all subsequent requests. I'll start with the user flow next.
```

---

### Phase 2 — Information Architecture & User Flow

**Purpose:** Define the screen hierarchy and navigation structure.

**Prompt Template:**

```
Create the user flow and screen structure for {app_name}.

The main flow should be:
{primary_flow}

Screen hierarchy:
{screen_tree}

Also include:
- Settings
- Empty states for each main screen
- Error states for data-dependent screens
- Loading states

Output the complete screen map with navigation relationships.
Do NOT design any UI yet — only the structure.
```

---

### Phase 3 — Design System

**Purpose:** Lock in visual consistency before generating any screen.

**Prompt Template:**

```
Create a design system for {app_name}.

Style Direction:
- Industry: {industry}
- Vibe: {design_vibe_1}, {design_vibe_2}, {design_vibe_3}
{if reference_apps}- Reference apps: {reference_apps}{end}

Colors:
{if brand_colors}
- Primary: {primary_color}
- Accent: {accent_color}
- Define Background, Surface, Text, Success, Warning, Error colors that complement the brand
{else}
- Choose a color palette that fits a {industry} app with a {design_vibe} feel
- Define: Primary, Accent, Background, Surface, Text (primary + secondary), Success, Warning, Error
{end}

Typography:
{if font_preference}
- Use {font_preference}
{else}
- Choose a modern sans-serif font appropriate for {industry}
{end}
- Define heading hierarchy (H1-H4), body, caption, button text sizes
- Specify font weights for each level

Components (design all of these):
- Buttons (primary, secondary, ghost, disabled states)
- Cards (content card, feature card)
- Bottom navigation / Tab bar
- Input fields (default, focused, error, disabled)
- Empty state template
- Error state template
- Loading skeleton

Spacing:
- Define a consistent spacing scale (4px base)
- Border radius system (small, medium, large)

Keep this design system consistent across ALL screens that follow.
```

---

### Phase 4 — Screen Generation (Batched)

**Prompt Template:**

```
Using the design system created above, generate these screens for {app_name}:

Batch {N} — {batch_label}:
{for each screen in batch}
{i}. {screen_name}
   - Purpose: {what this screen does}
   - Key elements: {list main UI elements}
   - Data shown: {what data appears}
{end}

Rules:
- Use ONLY the design system defined earlier (colors, typography, components, spacing)
- Maintain visual consistency with previously generated screens
- Design for {platform}
- Show the populated/normal state
```

---

### Phase 5 — Interactive Prototype

**Prompt Template:**

```
Connect the screens of {app_name} into an interactive prototype.

Interactions:
{for each flow_connection}
{source_screen} → {action/trigger} → {destination_screen}
{end}

Bottom navigation should switch between:
{tab_1}, {tab_2}, {tab_3}, {tab_4}

Back navigation:
- All detail screens should have a back button returning to parent
- Quiz flow should NOT allow back (forward-only)

Do not change any screen designs. Only add navigation and interactions.
```

---

### Phase 6 — State Coverage

**Prompt Template:**

```
Create the following states for {app_name} screens.
Use the existing design system. Do not change the normal/populated designs.

{for each screen_with_states}
{screen_name}:
{for each state}
- {state_name}: {description of when this state appears}
{end}
{end}
```

---

### Phase 7 — Iteration & Refinement

**Prompt Template:**

```
Improve the {screen_name} screen of {app_name}.

Current issue:
{describe what feels wrong}

Requested changes:
{for each change}
- {specific improvement}
{end}

Constraints:
- Keep the existing design system (colors, typography, spacing, components)
- Keep all existing functionality
- Do not change other screens
```
