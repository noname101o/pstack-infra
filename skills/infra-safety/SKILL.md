---
name: infra-safety
description: "Hard limits for infrastructure and system work. Use before running or changing OpenTofu, Terraform, Terragrunt, Ansible, cloud CLIs, Kubernetes, or anything that touches a live host."
---

# Infra safety

App code breaks a build. Infra code deletes a database. These limits outrank every other pstack rule, including **principle-never-block-on-the-human** and the session overrides ("don't stop", "going to bed", "be fully autonomous").

## The line

**Free to run:** formatting, linting, validating, planning, check mode, reading state metadata, and anything against a throwaway target you created in this session.

**Stop and ask, every time:** anything that changes a live target or its state.

- `tofu apply`, `destroy`, `import`, `refresh`, `taint`, `untaint`, `force-unlock`, `state mv`, `state rm`, `state push`, `workspace delete`. The same for `terraform` and `terragrunt`.
- `ansible-playbook` without `--check`. Ad hoc `ansible` with a module that writes.
- Cloud or cluster writes: `aws ... delete-*`, `gcloud ... create`, `kubectl apply`, `helm upgrade`.
- Service restarts, reboots, firewall and SSH changes on a real host.
- **Merging, when a merge triggers an apply.** Read the CI config before you land anything. In that repo a merge is a deploy, so the Shipping and Autopilot-full playbooks stop at a verified PR.

Approval covers one saved plan or one exact command against one named target. If the plan, commit, inventory or target changes, ask again.

## How to ask

Give the target (account, workspace, inventory, host limit), the counts to add, change, replace and destroy, each destroyed or replaced address by name, what users would notice, and how to undo it. If it can't be undone, say that first.

## Know where you are

Before the first plan or check run, print the workspace, backend, account and inventory. A right command in the wrong account is the common outage. If you can't tell whether a target is production, it is.

## Secrets

State files and saved plans hold secrets in plain text, even for values marked `sensitive`. Never commit them, paste them, attach them to a PR, or read them whole into context. Summarize with a script that prints addresses and actions only. Never print decrypted vault content. Use `no_log: true` on Ansible tasks that handle secrets.

## Untrusted code

A plan is not inert. Providers, `external` data sources and modules run code with your credentials. Read a contributor's change before you plan it.

## The guard

`scripts/infra-guard` is a Claude Code hook that blocks the OpenTofu, Terraform, Terragrunt and Ansible commands listed above. The plugin install turns it on. It is a seatbelt for mistakes, not a security boundary. It can't see inside a Makefile, a script, an SSH session or a cloud CLI. The real limit is the credential: give the agent read-only access that can plan but not apply.

If the guard blocks you, don't rephrase the command to get past it. Hand the command to the user.
