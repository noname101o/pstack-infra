---
name: gpu-hosts
description: "Keep NVIDIA GPU hosts working through kernel and driver updates. Use when nvidia-smi fails, a driver breaks after a reboot, or when planning patches for GPU servers, hypervisors and training runners."
---

# GPU hosts

Read **infra-safety** first. Kernel and driver changes on a real host always wait for a human. Commands are for Ubuntu and Debian.

## `nvidia-smi` stopped working

Look before you fix:

```bash
uname -r
cat /proc/driver/nvidia/version          # the module that is loaded, if any
dkms status
dpkg -l | grep -E 'nvidia|linux-(image|headers|modules)'
journalctl -k -b | grep -iE 'nvidia|nouveau|module verification'
grep -h ' install ' /var/log/dpkg.log | tail -n 40
```

| What you see | Likely cause |
|---|---|
| `Driver/library version mismatch` | Packages were updated under a loaded module. A reboot usually fixes it. |
| No module for this kernel | A new kernel arrived without a matching driver. |
| A key or verification error | Secure Boot rejects an unsigned DKMS module. |
| `dkms status` is empty, no driver packages | A `.run` installer. It doesn't follow kernel updates. |

**Today:** boot the previous kernel, or install the module for the running one. Before you reboot, check who has jobs on the machine and that you can reach a console.

## The structural fix

Unattended upgrades install a kernel that nobody matched to the driver. So:

1. Install the driver as packages. Ubuntu recommends its prebuilt, signed `linux-modules-nvidia-*` packages, and DKMS only for custom kernels or when no prebuilt module exists. Use the metapackage for the kernel flavour, so that module and kernel move together.
2. Exclude kernel **and** NVIDIA packages from unattended upgrades on GPU hosts, through `Unattended-Upgrade::Package-Blacklist`. Leave other security updates on.
3. Roll both out through Ansible: one test node, then batches with `serial`.
4. After the reboot, check the GPU count from `nvidia-smi -L` against what the host should have, and run a small CUDA job in a container. `nvidia-smi` alone doesn't prove that a container can use the GPU.
5. Alert when that check fails, so the next break shows up before a user does.

## A held kernel is a debt

An excluded kernel gets no security fixes, so pair every hold with a patch rhythm and an owner. Set a deadline for critical fixes. Read the distribution's own tracker, because distributions can ship the same fix weeks apart. If no fix exists yet, record the mitigation and the date you'll look again.

Never lift the hold everywhere at once to catch up.

## Hypervisors

With passthrough, the guest owns the driver and the host must not load it. Patch host and guest separately. A host reboot stops every VM on it, so list them and their owners first.
