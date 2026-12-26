---
name: ci-runners
description: "Run and secure self-hosted CI and ML training runners, and the GitHub Actions workflows on them. Use for full disks, Docker cleanup, ephemeral runners, job queues, cloud burst capacity and workflow hardening."
---

# CI and training runners

Read **infra-safety** first. Runners execute other people's code with your network and credentials.

## Disk is full

1. **Look:** `df -h`, `df -i`, `docker system df -v`. Find out what grew: images, build cache, the training platform's cache, or logs.
2. **Today:** remove images and build cache only. Volumes, datasets and checkpoints are data, so ask first.
3. **Structural:** a scheduled cleanup with a threshold, an alert before that threshold, Docker's data on its own disk, shared base images, and runners that start clean.

[`scripts/runner-cleanup`](./scripts/runner-cleanup) does the scheduled part. It is a dry run unless you pass `--apply`. It never touches volumes, skips while a job runs, and exits 1 whenever the disk stays too full, so a failed unit is your alert. [`examples/ansible/runner-cleanup.yml`](../../examples/ansible/runner-cleanup.yml) installs it on a timer.

Know its limit: Docker's `until` filter goes by when an image was **built**, not when it was last used. An old base image goes if no container uses it, which costs a fresh pull. An image that exists only on that runner is gone for good. Label those `keep` or push them.

This is a fixed-rule job, so run the script on a timer and not through an agent. An agent on autopilot fits what a fixed rule can't judge, such as finding out why the disk keeps filling up.

## Clean runners

- Register GitHub runners with `--ephemeral`, so each takes one job. That only cleans up if the machine or container is replaced afterward too.
- Training runners hold large caches. Weigh a clean start against pulling the same data again.
- Build runners from Ansible or an image. If you can't rebuild one from code, it's a pet.

## Workflow security

- Never attach a self-hosted runner to a public repo. Anyone who opens a pull request could run code on it.
- Pin third-party actions to a full commit SHA, with the version in a comment.
- Set `permissions: contents: read` at the top. Raise it per job.
- Reach the cloud through OIDC, not a stored key. Restrict the trust to the repo **and** the branch or environment.
- `pull_request_target` with a checkout of the contributor's code hands them your secrets.
- Pass untrusted values such as PR titles through `env:`, never straight into `run:`.
- Docker group membership or access to the Docker socket equals root on that host.

## Training queues

A FIFO queue makes a ten-minute job wait behind a three-day run. Before you change it, measure wait time by job type. Then try the queues or priorities the platform already has. Separate short and long jobs first.

## Burst capacity

Cloud runners cost money while idle. Every burst has an owner, a maximum count, a budget alert and an automatic shutdown. Starting one spends money, so get approval.
