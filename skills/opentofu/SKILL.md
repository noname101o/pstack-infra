---
name: opentofu
description: "Write, refactor, review and verify OpenTofu or Terraform code. Use for .tf and .tofu files, modules, plans, state moves, imports, provider upgrades and drift."
---

# OpenTofu

Read **infra-safety** first. Examples say `tofu`. Use `terraform` when the repo does, and don't switch a repo between them as a side effect.

## Verify

Cheapest first. Stop at the first failure.

1. `tofu fmt -check -recursive`
2. `tofu init -backend=false && tofu validate` for syntax and types, with no backend access. Run it in a scratch copy if the directory is already initialized.
3. `tflint --recursive` and the repo's policy scanner, if it has one.
4. `tofu test`, after reading the test files. **A `run` block applies real resources by default.** Only run tests that set `command = plan`, use `mock_provider`, or target a sandbox the user named.
5. `tofu plan -out=tfplan`, then the gate:

```bash
tofu show -json tfplan | <this skill>/scripts/plan-gate --expect no-destroy
```

`validate` passing is not proof. The plan is the proof, and only for the workspace and variables it ran with. Delete `tfplan` when you finish.

`plan-gate` prints addresses and actions, never values.

| Expectation | Passes when |
|---|---|
| `--expect no-changes` | nothing changes. Moves are allowed. Use for refactors. |
| `--expect no-destroy` | nothing is destroyed, replaced or forgotten. The default. |
| `--allow ADDRESS` | exempts one exact address the user agreed to. Repeatable. |

Changes to roles, groups, teams and policies fail in both modes until you allow each address, because granting access is only a `create`. The gate knows access resources by type name, so it can miss an unusual one. Read the plan too.

## Write

- `for_each` over stable keys, not `count` over a list. Removing the first item of a `count` list shifts every later address.
- Type every variable. Add `validation` where a wrong value would plan cleanly and break later.
- Pin module versions. Constrain provider versions and commit `.terraform.lock.hcl`.
- Put `prevent_destroy` on data stores. It does not help if someone deletes the whole block, so the plan gate still matters.
- `ignore_changes` needs a comment naming who owns the attribute. Otherwise it hides drift.
- `sensitive = true` hides a value from output. It is still in state.
- Don't add a module for one caller. Three similar resources beat a module with twelve flags.

## Refactor without touching anything

Rename or move with a `moved` block, never `state mv`. It is reviewed, versioned, and runs in every workspace. Adopt existing resources with an `import` block. Stop managing one without destroying it with a `removed` block, checking the syntax for your version. Keep `moved` blocks until every workspace has applied them.

Done means `--expect no-changes` passes in **every** workspace that uses the module.

## Read a plan

- `-/+` and `+/-` are replacements. Find the attribute marked `forces replacement` and say what is lost.
- `(known after apply)` on an identifier can cascade replacements into dependents.
- A change you didn't write is drift or a provider upgrade. Explain it before you go on.
- `-target` hides the rest of the plan. It is for recovery, not routine work.
