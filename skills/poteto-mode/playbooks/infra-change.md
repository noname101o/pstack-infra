### Infra change

**You own the plan. You own the apply too where autopilot covers it, and the human owns the rest.** For new or changed infrastructure or host config. A structure-only change goes to **State refactor**.

1. Read the **infra-safety** skill, then the one for the tool: **opentofu**, **ansible** or **system-config**. Print the target: workspace, account, inventory. Read CI to learn whether a merge applies.
2. Record the baseline before you edit. Plan or check the untouched code. If it isn't clean, stop and run **Drift** first, or your diff will carry someone else's change.
3. Write down the expected effect before you plan: which addresses or hosts change, and how. Name what could be lost.
4. Make the smallest change that gets there. Delegate the edit with your configured feature model when it spans files. Tell the delegate it may not apply.
5. Verify with the skill's ladder. Compare the plan with step 3 line by line. An effect you didn't predict is a finding, not noise. Run every environment that uses the module or role.
6. Run **blast-radius** when the change touches shared modules, networking, identity, DNS or a data store.
7. Run **Opening a PR**. The body carries the action summary, each destroy or replace by address, the rollback, and any order the applies must follow. Never paste a raw plan.
8. If autopilot covers it, apply the saved plan yourself per **infra-autopilot**. If not, hand over the exact command and the check that proves it worked, and apply only when the user approves that plan. Either way, rerun the plan afterward and expect no changes.

**Reply:** what will change and where, destroys and replacements first, the evidence, the rollback, and what ran or what the human must run.
