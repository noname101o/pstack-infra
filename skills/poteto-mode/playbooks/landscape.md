### Landscape

**Know what exists before you change it.** For a new job, a takeover, or a system nobody documented. Read-only from start to finish.

1. Read **infra-safety**, its context file and **infra-docs**. Confirm that your access is read-only, and record who granted it.
2. Collect what is already written: repos, configs, tickets, old incidents. Derive the first inventory from code and read-only commands.
3. Fill the inventory template. Give each component an owner, a backup status and a monitoring status, or "unknown".
4. Follow two flows from start to finish: one code change from commit to production, and one long job from submission to result. Name each machine, credential and queue on the way.
5. Mark single points of failure, and anything only one person understands.
6. Prepare short talks with the people who run it today. Ask what breaks most, what they wait for, what isn't documented, what they'd hand over first, and what works well.
7. Turn the findings into a risk list and a priority table. Put one small, visible win at the top, such as a disk alert.
8. Propose no large change yet. List the open questions and who can answer each.

**Reply:** the biggest risks first, the inventory, the unknowns, the first win, and the questions for people.
