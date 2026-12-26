---
name: infra-docs
description: "Write infrastructure documents people use under pressure: inventories, runbooks, postmortems, incident logs, risk lists, priority tables and ADRs. Use when documenting a server, service, incident or decision."
---

# Infra docs

Start from a template in [`templates/`](./templates/) and cut what doesn't apply. Write prose through the **unslop** skill.

| Document | Template |
|---|---|
| What exists, who owns it, what is unknown | [`inventory.md`](./templates/inventory.md) |
| How to run and restore one component | [`runbook.md`](./templates/runbook.md) |
| What broke and how long it took | [`incident-log.md`](./templates/incident-log.md) |
| What an incident taught us | [`postmortem.md`](./templates/postmortem.md) |
| What to do first | [`priorities.md`](./templates/priorities.md) |
| Why we chose this | [`adr.md`](./templates/adr.md) |

## Rules

- **"Unknown" is a finding.** Write it down. A guess that looks like a fact is worse than a gap.
- Date every claim you checked, and say how: a command, a person, or a config file.
- Derive inventories from configs and read-only commands where you can. A human checks the result.
- Start runbooks with the least documented, most critical component.
- A runbook is done when someone else has followed it. Until then, mark it untested.
- Postmortems are blameless. Name systems and gaps, not people.
- Never write a secret down. Write where it is kept.
- Hostnames, addresses and weaknesses belong in a private repo.
