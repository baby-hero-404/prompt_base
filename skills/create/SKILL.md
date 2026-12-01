---
name: create
description: "Use when the user runs /create to start a new application from a natural-language request, with clarifying questions and a plan before building. Only on explicit request."
disable-model-invocation: true
---

# /create - Create Application

$ARGUMENTS

---

## Task

This command starts a new application creation process.

### Steps:

1. **Request Analysis**
   - Understand what the user wants
   - If information is missing, ask (see "Before Starting")

2. **Project Planning**
   - Use the `app-builder` skill: pick a template and the stack
   - Write the plan as an OpenSpec set (`openspec-authoring` skill)
   - Get the user's approval before building

3. **Application Building (After Approval)**
   - Follow the phases in `app-builder` (`build-pipeline.md`): data, server, UI, quality
   - Delegate to subagents only where `build-pipeline.md` says it helps

4. **Preview**
   - Start the dev server with the project's own command (e.g. `npm run dev`)
   - Present the URL to the user

---

## Usage Examples

```
/create blog site
/create e-commerce app with product listing and cart
/create todo app
/create Instagram clone
/create crm system with customer management
```

---

## Before Starting

If request is unclear, ask these questions:
- What type of application?
- What are the basic features?
- Who will use it?

Use defaults, add details later.
