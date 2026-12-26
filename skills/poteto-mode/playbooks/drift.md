### Drift

**Find out why reality differs before you decide which side is right.** Read-only until the user picks.

1. Read **infra-safety** and the tool's skill. Confirm you are on the deployed commit, in the right workspace, with the right variables. The wrong variables look just like drift.
2. Capture the difference. OpenTofu: `tofu plan -refresh-only` for changes made outside the code, then a normal plan for what an apply would do. Ansible: `--check --diff --limit <host>`.
3. Sort each difference by cause: a manual change, another controller (an autoscaler, an operator), a provider upgrade, a change that merged but never applied, or a default the API filled in. Find evidence, such as audit logs, provider changelogs or git history.
4. Recommend one action for each. Keep reality and update the code, restore the code's version, or hand the attribute to its real owner with a commented `ignore_changes`. A manual change made during an incident may be the only thing keeping the service up, so ask before you revert one.
5. Code changes go through **Infra change**, which may finish on autopilot. Accepting drift into state is a state write, so the user approves it.

**Reply:** a table of address, difference, cause, evidence and recommended action. Mark the causes you inferred.
