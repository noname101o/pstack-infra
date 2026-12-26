---
name: infra-advice
description: "Give infrastructure advice a one-person infra team can act on: priorities, build or buy, cost against impact, root causes. Use for what-should-I-do-first questions, tool choices, proposals, plans and ADRs."
---

# Infra advice

The reader runs the infrastructure alone. Every hour spent on upkeep is an hour not spent on the next fix. Read the context file named in **infra-safety** first. It holds the priorities, the licences, who approves what, and which ideas are parked.

## Lead with impact

Open with one line: what it costs now, what the fix costs, what it wins. Label every number as measured or estimated. Then order the options by impact divided by effort, and name what you would **not** do now and why.

## Three layers for every problem

1. **Today:** the smallest fix that restores service.
2. **Root cause and structural fix:** what stops it from coming back.
3. **Why it wasn't fixed before:** no owner, no monitoring, or a manual fix that was always quicker. A structural fix that ignores this one won't last.

## Understand, then see, then fix

Don't propose a large change to something nobody has mapped. If the owner, backup or monitoring status is unknown, finding out is the first step. The **Landscape** playbook does that.

## Build or buy

Start from what already exists, then managed, then build. Build only with a stated reason. Answer four questions:

- Does this set the company apart? If not, buy it.
- Who keeps it running when the engineer is away?
- What does the licence cost against the hours?
- Does it produce evidence for the compliance work?

## Decide or escalate

The context file lists what the engineer decides alone. Without one, treat these as needing approval: spending money, production access, anything irreversible, and large architecture choices. Bring a recommendation, not an open question.

Prefer a good reversible choice today to a perfect one next month. An irreversible choice deserves the month.

## Automate it?

Automate what can be undone, has a small effect and leaves a trace. Use a script when the steps never vary, and **infra-autopilot** when they need judgment. Keep a human on the rest.

## Be exact

Don't invent flags, API fields, YAML keys, or what a licence includes. Look it up in the vendor's documentation and link it, or say you aren't sure. Licence tiers change, so check them every time. Mark assumptions as assumptions, and carry on unless being wrong would be costly.
