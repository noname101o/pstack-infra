---
name: infra-autopilot
description: "Run infrastructure work unattended, within limits a human set. Use for overnight or scheduled runs, automatic applies, self-healing tasks, and deciding what is safe to automate."
---

# Infra autopilot

Read **infra-safety** first. Autopilot lets you finish the job yourself where a human switched it on. It is off until `~/.config/pstack-infra/autopilot.json` exists.

## Three kinds of work

| | What | Who |
|---|---|---|
| **Always runs** | Read, plan, check, document, open pull requests, triage alerts | You |
| **Runs on autopilot** | Applies in listed directories, listed commands | You, within the policy |
| **Stays covered** | Destroying or replacing resources, deleting data, access, secrets, state edits, kernels and drivers, spending money, security incidents | A human, always |

The test for the middle row: it can be undone, few people notice if it goes wrong, and someone can see that it ran. If one of those is missing, it doesn't belong there. If the steps never vary, use a plain script on a timer instead of an agent.

## The policy

Start from [the example](./templates/autopilot.example.json). Only a human edits it. You may suggest a change, with the evidence for it.

- `tofu_apply`: directories where you may apply a **saved** plan. The guard runs `plan-gate` on that plan first, so it never destroys, replaces or changes access. Every workspace in the directory must be listed. Give each environment its own directory. The gate can't see cost, so ask before you create machines or other paid resources, even here.
- `commands`: exact `ansible-playbook`, `ssh`, `kubectl` or `helm` commands. They run only from a clean checkout of code that is already on `trunk`, so nobody can edit a playbook and run it in one go.
- `max_per_day`: the most autopilot runs in 24 hours.

Each run is written to `autopilot.log` next to the policy. If a file named `STOP` is there, everything on autopilot stops. You may create it. Only a human removes it.

The guard enforces this in Claude Code. In another agent the policy is a rule you follow, not one that is enforced.

## One run

1. State the goal and how you'll know it worked, before you change anything.
2. Read the policy and the log. Work out which steps you can finish and which need a human.
3. Save a plan, or do the check-mode run. Compare it with what you expected. A surprise ends the run, even if the gate passes.
4. Run one change, as one plain command. Don't chain commands.
5. Prove it: plan again and expect no changes, and check the service from its user's side.
6. Report what ran, the proof, and what is waiting for a human.

## Stop yourself

- **The first failure ends autopilot.** Create `STOP`, restore service only with something the policy already allows, and report. Never retry an apply to see if it works this time.
- The same problem came back: the fix didn't work. Find the cause instead of running it again.
- The limit is reached, the environment looks different from what the plan assumed, or you can't tell which environment you're in.
- Anything that looks like a security incident.

Blocked isn't failed. Finish everything around the blocked step and leave the exact command ready.

## Widening it

Start with nothing listed. Move a task to autopilot after a human has approved the same kind of change several times without edits. Begin in dev, with one directory or one command. Review the log every month, and take out what surprised you.
