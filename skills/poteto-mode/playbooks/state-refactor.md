### State refactor

**The code moves. The infrastructure does not.** For renames, module extraction, `count` to `for_each`, and role restructuring.

1. Read **infra-safety** and the tool's skill. List every workspace, environment or inventory that uses this code.
2. Pin the contract. Each one must plan clean on the untouched code. Run **Drift** on any that doesn't.
3. Move one unit at a time. For OpenTofu, pair each move with a `moved` block in the same commit. Never use `state mv`.
4. After each move, run `plan-gate --expect no-changes`. For Ansible, run the new code on a host the old code converged and expect `changed=0`, then converge a fresh host.
5. If a move forces a replacement, it isn't a refactor. Split it out and route it to **Infra change**.
6. Repeat the final check in every place from step 1. One clean workspace says nothing about the others.
7. Run **Opening a PR**. List the moves and the result for each workspace.

**Reply:** what moved, the no-change proof for each workspace, and which `moved` blocks can go once all have applied.
