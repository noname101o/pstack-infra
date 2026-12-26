---
name: system-config
description: "Write and change Linux system configuration: shell scripts, systemd units, SSH, sudoers, firewall, web server and cron. Use for host config files and provisioning scripts."
---

# System config

Read **infra-safety** first. If Ansible or another tool owns the file, change it there. A hand edit is drift.

## Check before you load

Every daemon that can validate its config should do so before a reload.

| Config | Check |
|---|---|
| Shell script | `bash -n file` and `shellcheck file` |
| systemd unit | `systemd-analyze verify file` |
| sshd | `sshd -t -f file` |
| sudoers | `visudo -cf file` |
| nginx | `nginx -t` |
| nftables | `nft -c -f file` |

A valid file can still lock you out. The checks read syntax, not intent.

## Don't lose the host

SSH, sudo, firewall, network and boot changes can cut off the only way in. For these, ask the user to confirm all of the following before anything loads:

1. A second session or a console is open.
2. A timed rollback is armed, such as `systemd-run --on-active=5min <restore command>`, and the restore command has been tested.
3. After the reload, a **new** login works. The old session proves nothing.

Only then cancel the rollback.

## Scripts

- Start bash with `set -euo pipefail`, and know its gaps: `-e` is off inside `if`, `&&` and `||`.
- Quote every expansion. Guard deletes: `rm -rf -- "${dir:?}/cache"`.
- Make a second run safe. Test for the state, then change it. Write to a temporary file in the same directory and `mv` it into place.
- Clean up with `trap ... EXIT`. Use `flock` when two runs could overlap.
- Pin a version and verify a checksum for anything you download. No `curl | bash`.
- Give destructive scripts a `--dry-run`, and test that it writes nothing.

## systemd

- Override with a drop-in (`systemctl edit`), not a copy of the vendor unit.
- `daemon-reload` rereads units. It does not restart the service.
- `After=` sets order only. Add `Requires=` or `Wants=` for a dependency.
- Prefer a timer to cron when you need logs, missed runs or overlap protection.

Done means the service is active, does its job for a client, and does so again after a restart. Prove that on a throwaway host.
