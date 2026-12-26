---
name: access-management
description: "Manage access as code for Entra ID, Azure RBAC and GitHub with OpenTofu: groups, role matrices, imports, onboarding, offboarding and access reviews. Use for any change to who can do what."
---

# Access management

Read **infra-safety** and **opentofu** first. The agent proposes access. A human approves every change, including the small ones.

## Principles

- Grant to groups and teams, never to a person. Joining or leaving a group is onboarding and offboarding.
- One source of identity. One file that says who gets what.
- Least privilege, at the narrowest scope: a resource group, not a subscription.
- Built-in roles before custom ones.
- Never as a shortcut: Owner, a global admin role, or a shared account.

## The matrix

Keep it in YAML and let OpenTofu read it with `yamldecode`. See [`examples/access/matrix.yaml`](../../examples/access/matrix.yaml).

```bash
<this skill>/scripts/check-matrix matrix.yaml
```

It fails on forbidden roles, grants to individuals, write access to a whole subscription, `admin` on a repo without a reason, and temporary access that has expired or has no end date. Run it on every pull request **and** on a daily schedule. An end date in a file removes nothing until someone applies the change.

GitHub's API and provider call the read role `pull` and the write role `push`.

## Starting from manual access

1. Inventory first, read-only: role assignments, group members, team and repo permissions, outside collaborators, deploy keys, app installations, service principals.
2. Compare that with what people need. Don't codify an accident.
3. Adopt what stays with `import` blocks. Recreating it would cut people off for a moment.
4. The first plan after an import should change nothing.
5. Remove leftovers in their own pull request, one team at a time, with a way back.

Production and customer data come first. Dev and test can stay coarse for now.

## Plans that change access

An access grant is a `create`, so a plan can hand out Owner and still destroy nothing. `plan-gate` therefore fails on every access change until you name it with `--allow ADDRESS`. List each one in the pull request in plain words: who gains what, where, until when.

## The pipeline

- Plan on a pull request with a read-only identity. Apply after merge with a different one, behind an environment that requires approval.
- Use OIDC, with the trust tied to that environment.
- The apply identity can grant itself anything, so it is the most valuable account you have. Alert on every use outside the pipeline.
- Keep state remote, locked, encrypted and readable by few.
- Keep a break-glass account outside the code. Store it offline, alert on every sign-in, and test it on a schedule.

## Someone is blocked now

Give a small role on one resource group with an end date, and log it as debt. Review exceptions monthly.

## Licences decide what's possible

Check the vendor's page before you design around a feature. At the time of writing, Entra PIM and access reviews need ID P2 or ID Governance, dynamic groups need ID P1, and GitHub SAML SSO and team sync need Enterprise Cloud. Without them, use end dates in the matrix and a manual review on a calendar.
