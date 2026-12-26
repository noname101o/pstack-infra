---
name: security-controls
description: "Build the technical controls behind ISO 27001 and SOC 2: logging, SIEM, privileged access, patching, backups, change management and evidence. Use for audit preparation, security gaps and suspected incidents."
---

# Security controls

You build the controls and the proof that they run. The auditor judges them. Don't claim that a control satisfies a clause. Map it to one and let the compliance owner confirm.

## The controls

| Control | Working looks like | Evidence that makes itself |
|---|---|---|
| Access | Groups, least privilege, reviews on a calendar. See **access-management** | Pull requests, review records |
| Admin rights | Few, temporary, logged | Activation and sign-in logs |
| Logging | Central, and out of reach of the admins it records | Retention settings, sample queries |
| Patching | A rhythm, a deadline for critical fixes, a list of exceptions. See **gpu-hosts** | Patch reports by host |
| Backups | Restores tested on a schedule | A dated restore record, with the time it took |
| Changes | Pull request, review, plan, approval | Git history |
| Secrets | In a vault, scanned for in repos | Scan results, rotation dates |

A backup nobody has restored is a hope. Test the most critical, least documented server first.

## Order

1. Know what exists and who can reach it.
2. Turn on the logs you already pay for, and ship them somewhere central.
3. Restore one backup.
4. Then buy or build more.

Prefer a managed SIEM and a compliance platform to building either. Check log volume before you connect a source, since many SIEMs bill by it.

## A suspected incident

Stop and tell the user at once. A human leads it.

- Don't reboot, reimage, delete or "clean up". That destroys evidence.
- Isolate only when the user approves. Note times in UTC.
- Don't tell the attacker you noticed, for example through a public ticket.
- For a leaked secret, revoke it first and investigate after. Removing it from Git isn't enough.
- Customer data may bring legal deadlines. Escalate early.

## Containers

Containers share the host's kernel, so they aren't a hard wall between tenants. Rootless engines shrink the damage. MicroVMs isolate better but complicate GPU access. Weigh those only once patching and access are in order.
