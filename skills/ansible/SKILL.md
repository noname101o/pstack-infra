---
name: ansible
description: "Write, refactor, review and verify Ansible playbooks, roles, inventories and templates. Use for playbook or role changes, idempotence failures, Molecule tests and check-mode runs."
---

# Ansible

Read **infra-safety** first.

## Verify

Cheapest first. Stop at the first failure.

1. `ansible-lint`
2. `ansible-playbook --syntax-check <playbook>`
3. `ansible-playbook --list-hosts <playbook> -i <inventory> --limit <limit>`. Read the list. A typo in a group name can widen or empty it.
4. **Run it twice on a throwaway target.** Prefer the repo's Molecule scenario: `molecule test` includes the idempotence step. Check that its driver points at something disposable. Without Molecule, use a fresh container or VM and gate the second run:

```bash
ansible-playbook ... | <this skill>/scripts/recap-gate
```

5. `ansible-playbook --check --diff --limit <one host>` against the real inventory, once the user has named it. Diffs can print secrets, so set `diff: false` or `no_log: true` on those tasks.

Check mode is a hint, not proof. `command` and `shell` tasks are skipped, later tasks that depend on them can fail or mislead, and a task with `check_mode: false` **really runs**. Search for `check_mode: false` before you trust `--check`.

`recap-gate` fails if any host changed, failed or was unreachable, or if no host ran at all.

## Write

- Use a module before `command` or `shell`. When you must shell out, set `creates`, `removes` or an honest `changed_when`.
- `changed_when: false` is for commands that only read. On a command that writes, it fakes idempotence.
- Never use `ignore_errors` to get past a failure. Use `failed_when` with the exact condition you accept.
- Use fully qualified names, such as `ansible.builtin.template`.
- Validate config before it lands: `validate: /usr/sbin/sshd -t -f %s`.
- Restart through handlers, so a run with no changes restarts nothing.
- Use `state: present` with a pinned version. `state: latest` makes each run a surprise upgrade.
- Set explicit `mode`, `owner` and `group` on files. Quote modes: `"0644"`.
- Put defaults in `defaults/`. Things in `vars/` are hard to override.
- On fleets, use `serial` and `max_fail_percentage`, so a bad change stops at the first batch.

## Refactor

Pin the behavior first: converge a throwaway host with the old code, then run the new code on that same host. Done means the new code reports `changed=0`. Then converge a fresh host with the new code alone, because the first check can't see a step you dropped.
