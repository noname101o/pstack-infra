### Incident

**Restore service, keep the evidence, then make it the last time.** For something broken now on a server, runner or service.

1. Read **infra-safety** and the skill for the component. If it might be a security incident, stop here and follow **security-controls**.
2. Scope it. Who is blocked, since when, and what changed just before? Write the times down as you go.
3. Look, read-only. Save the logs and state a restart would wipe.
4. Rank the hypotheses and test the cheapest first. One change at a time.
5. Propose the smallest fix that restores service, with its risk and rollback. Run it yourself if autopilot covers it. Otherwise the user runs it, or approves the exact command.
6. Prove it from the side of the person who was blocked. A green unit is not proof.
7. Find the root cause as in **Bug fix**, steps 2 to 4. Say so if it's still a guess.
8. Close all three layers from **infra-advice**: today's fix, the structural fix, and why it wasn't there. Add an alert that would have caught it earlier.
9. Add a row to the incident log and draft a follow-up ticket. Write a postmortem if people were blocked for long or it has happened before. Use the **infra-docs** templates.

**Reply:** is it restored and how you know, the cause (proven or suspected), the three layers, and what the human must still do.
