---
name: infra-safety
description: "Hard limits for infrastructure and system work. Use before running or changing OpenTofu, Terraform, Terragrunt, Ansible, cloud CLIs, Kubernetes, or anything that touches a live host."
---

# Infra safety

App code breaks a build. Infra code deletes a database. These limits outrank every other pstack rule, including **principle-never-block-on-the-human** and the session overrides ("don't stop", "going to bed", "be fully autonomous"). Only the autopilot policy widens them.

## Read the context

Look for the engineer's context file at `$PSTACK_INFRA_CONTEXT`, or else at `~/.config/pstack-infra/context.md`. It says what runs here, who approves what, and what is still unverified. Follow its reply language. It can make these limits stricter. Only the autopilot policy makes them looser. If there is none, say so once, carry on, and offer [the template](./templates/context.example.md).

Its environment section describes the past. Check it against the real system before you rely on it, and suggest an edit when it's wrong.

## The line

**Free to run:** formatting, linting, validating, planning, check mode, reading state metadata, and anything against a throwaway target you created in this session.

**Runs on autopilot:** the applies and commands a human listed in `~/.config/pstack-infra/autopilot.json`. Follow **infra-autopilot** and finish the job without asking. With no policy, autopilot is off.

**Stop and ask:** every other change to a live target or its state.

- `tofu apply`, `destroy`, `import`, `refresh`, `taint`, `untaint`, `force-unlock`, `state mv`, `state rm`, `state push`, `workspace delete`. The same for `terraform` and `terragrunt`.
- `ansible-playbook` without `--check`. Ad hoc `ansible` with a module that writes.
- Cloud or cluster writes: `aws ... delete-*`, `gcloud ... create`, `kubectl apply`, `helm upgrade`.
- Service restarts, reboots, kernel, driver, firewall and SSH changes on a real host.
- Any change to who can access what, at any size. See **access-management**.
- Deleting data. Volumes, datasets, model checkpoints, media, logs and backups are data. Say whether a tested backup exists.
- Spending money: cloud capacity, paid tools, licences.
- Anything about a suspected security incident. See **security-controls**.
- **Merging, when a merge triggers an apply.** Read the CI config before you land anything. In that repo a merge is a deploy, so the Shipping and Autopilot-full playbooks stop at a verified PR. The exception is a pull request whose only applies are in directories on autopilot, with `plan-gate` passing on the head you merge.

These never go on autopilot: destroying or replacing resources, deleting data, access, secrets, state edits, kernels and drivers, money, and security incidents.

Approval covers one saved plan or one exact command against one named target. If the plan, commit, inventory or target changes, ask again.

## How to ask

Give the target (account, workspace, inventory, host limit), the counts to add, change, replace and destroy, each destroyed or replaced address by name, what users would notice, and how to undo it. If it can't be undone, say that first.

## Know where you are

Before the first plan or check run, print the workspace, backend, account and inventory. A right command in the wrong account is the common outage. If you can't tell whether a target is production, it is.

## Secrets

State files and saved plans hold secrets in plain text, even for values marked `sensitive`. Never commit them, paste them, attach them to a PR, or read them whole into context. Summarize with a script that prints addresses and actions only. Never print decrypted vault content. Use `no_log: true` on Ansible tasks that handle secrets.

Never ask for a password, token or key in chat. If one appears, say that it must be revoked now, and don't repeat it.

## Untrusted code

A plan is not inert. Providers, `external` data sources and modules run code with your credentials. Read a contributor's change before you plan it.

## The guard

`scripts/infra-guard` is a Claude Code hook. The plugin install turns it on. It lets through what the autopilot policy covers, and otherwise blocks:

- the OpenTofu, Terraform, Terragrunt and Ansible commands above
- writes through `kubectl`, `helm` and `az`, and commands that print their secrets
- access changes and repo deletion through `gh`
- one-line SSH commands that restart, install, delete or prune on the other side
- edits to the autopilot policy, its log and its `STOP` file

It is a seatbelt for mistakes, not a security boundary. It can't see inside a Makefile, a script, an interactive SSH session or other cloud CLIs. The real limit is the credential: give the agent access that can plan but not apply, plus write access only where autopilot is on.

If the guard blocks you, don't rephrase the command to get past it. Hand the command to the user.
