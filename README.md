<p align="center">
  <picture>
    <source media="(max-width: 600px)" srcset="assets/panel-small.webp">
    <img src="assets/panel.webp" width="100%" alt="pstack-infra. Let it run. A panel of six chrome switches. Five are switched on. One sits under a closed, transparent orange cover.">
  </picture>
</p>

**pstack-infra** lets an AI agent run your infrastructure. Switch on what you trust it with, and it plans, applies, checks and reports by itself.

```
/plugin marketplace add noname101o/pstack-infra
/plugin install pstack@pstack-infra
```

For Claude Code, with `python3`. Uninstall the original pstack first, because this one keeps its name.

## What it does

- **Map** an environment nobody documented. You get an inventory, the risks and the unknowns.
- **Change** infrastructure. It plans, applies where you allow it, and proves that it worked.
- **Refactor** code without touching what runs. You get proof that every workspace plans with no changes.
- **Resolve** an incident. You get service back, the structural fix and the cause.
- **Explain** drift. You get a cause and a recommended action for each difference.

```
/pstack:poteto-mode the ci runners are out of disk. fix it and keep going.
```

## Switch it on

Autopilot starts off. One file turns it on, per directory and per command. This is `~/.config/pstack-infra/autopilot.json`:

```json
{
  "max_per_day": 10,
  "tofu_apply": [
    { "dir": "~/infra/envs/dev" }
  ],
  "commands": [
    { "dir": "~/infra", "run": "ansible-playbook -i dev runner-cleanup.yml" }
  ]
}
```

- **Applies** run only from a saved plan that destroys nothing, replaces nothing and changes nobody's access.
- **Commands** run only exactly as written, from code that is already merged.
- **Every run** is logged. The agent stops at the first failure, and a file named `STOP` switches everything off at once.

The agent can't edit this file through its normal tools. [How autopilot works](./skills/infra-autopilot/SKILL.md).

<br>

<p align="center">
  <img src="assets/covered.webp" width="100%" alt="Except this one. A single switch under a closed, transparent orange cover.">
</p>

## What stays covered

Destroying or replacing resources. Deleting data. Access and secrets. State edits. Kernels and drivers. Security incidents. The agent prepares these and leaves the last step to you.

**The guard behind this is a cover, not a lock.** It can't see inside scripts, Makefiles, interactive SSH sessions or every cloud CLI, and it allows `tofu test`, which can create real resources. It can't see cost either, and a new machine is only a "create" in a plan, so set a budget alert. Only give the agent write access where autopilot is on.

## Details

<details>
<summary><b>Skills</b></summary>
<br>

- [`infra-safety`](./skills/infra-safety/SKILL.md): the limits that always apply
- [`infra-autopilot`](./skills/infra-autopilot/SKILL.md): unattended work, and what is safe to automate
- [`infra-advice`](./skills/infra-advice/SKILL.md): priorities, build or buy, root causes
- [`infra-docs`](./skills/infra-docs/SKILL.md): inventories, runbooks, postmortems and ADRs
- [`opentofu`](./skills/opentofu/SKILL.md): modules, plans, state moves and imports
- [`ansible`](./skills/ansible/SKILL.md): playbooks and roles that are safe to run twice
- [`system-config`](./skills/system-config/SKILL.md): shell scripts, systemd, SSH and firewalls
- [`ci-runners`](./skills/ci-runners/SKILL.md): self-hosted runners, disk cleanup and workflow security
- [`gpu-hosts`](./skills/gpu-hosts/SKILL.md): NVIDIA drivers and kernel updates
- [`access-management`](./skills/access-management/SKILL.md): Entra ID, Azure RBAC and GitHub access as code
- [`security-controls`](./skills/security-controls/SKILL.md): the technical side of ISO 27001 and SOC 2

Five playbooks use them: [landscape](./skills/poteto-mode/playbooks/landscape.md), [infra change](./skills/poteto-mode/playbooks/infra-change.md), [state refactor](./skills/poteto-mode/playbooks/state-refactor.md), [incident](./skills/poteto-mode/playbooks/incident.md) and [drift](./skills/poteto-mode/playbooks/drift.md).

</details>

<details>
<summary><b>Checks</b></summary>
<br>

Scripts, so the answer is the same every time.

- [`plan-gate`](./skills/opentofu/scripts/plan-gate) fails when an OpenTofu plan destroys, replaces or changes access without approval
- [`recap-gate`](./skills/ansible/scripts/recap-gate) fails when a second Ansible run still changes something
- [`check-matrix`](./skills/access-management/scripts/check-matrix) fails when access is too broad, granted to a person or expired
- [`runner-cleanup`](./skills/ci-runners/scripts/runner-cleanup) fails when a runner's disk stays too full

```bash
pip install pytest pyyaml ansible-core
python3 -m pytest tests
```

Tests that need OpenTofu or Ansible run against the real tools, and skip when they are missing.

</details>

<details>
<summary><b>Your environment</b></summary>
<br>

Copy [the template](./skills/infra-safety/templates/context.example.md) to `~/.config/pstack-infra/context.md`. Describe what you run, who approves what, and what you don't know yet. Every infra skill reads it first. Keep it out of public repos, because it also shows where the gaps are.

</details>

## About

I'm [noname101o](https://github.com/noname101o), a system and infrastructure engineer. I spent 1.5 years as an ops and system engineer at a high-performance managed hosting provider, and I'm now moving into DevOps and infrastructure. I care about highly available systems, scaling, and AI that does real work in applications and backend workflows.

Built on [pstack](https://github.com/cursor/plugins/tree/main/pstack) by [Lauren Tan](https://github.com/poteto), whose way of working and general skills this repo keeps. Not affiliated with Lauren Tan or Cursor. [MIT licensed](./LICENSE), like the original. [UPSTREAM.md](./UPSTREAM.md) explains how updates are merged.
