import json
import os
import pathlib
import re
import shutil
import subprocess
import sys

import pytest
import yaml

ROOT = pathlib.Path(__file__).resolve().parent.parent
GUARD = ROOT / "skills/infra-safety/scripts/infra-guard"
PLAN_GATE = ROOT / "skills/opentofu/scripts/plan-gate"
RECAP_GATE = ROOT / "skills/ansible/scripts/recap-gate"


def guard(command, **env):
    payload = json.dumps({"tool_name": "Bash", "tool_input": {"command": command}})
    clean = {k: v for k, v in os.environ.items() if k != "PSTACK_INFRA_GUARD"}
    return subprocess.run([sys.executable, GUARD], input=payload, text=True, capture_output=True,
                          env={**clean, **env}).returncode


@pytest.mark.parametrize("command", [
    "tofu apply",
    "tofu -chdir=envs/prod apply -auto-approve tfplan",
    "terraform destroy",
    "/usr/local/bin/tofu apply",
    "cd prod && tofu apply",
    "cd prod\ntofu apply",
    "tofu plan -out=p; tofu apply p",
    "tofu \\\n  apply",
    "TF_LOG=debug tofu apply",
    "PSTACK_INFRA_GUARD=off tofu apply",
    "sudo -u deploy tofu apply",
    "timeout 60 tofu apply",
    "bash -c 'cd x && tofu apply'",
    "bash <<EOF\ntofu apply\nEOF",
    "echo $(tofu apply)",
    'echo "$(tofu apply)"',
    "if true; then tofu apply; fi",
    "echo a#b; tofu apply",
    "(tofu apply)",
    "yes | tofu apply",
    "tofu apply # it's fine",
    "tofu state rm aws_s3_bucket.x",
    "tofu state mv a b",
    "tofu workspace delete dev",
    "tofu force-unlock 123",
    "terragrunt run-all apply",
    "terragrunt run --all apply",
    "ansible-playbook site.yml",
    "ansible-playbook site.yml --diff --limit web",
    "ansible-playbook site.yml -e check=true",
    "ansible all -a 'reboot'",
    "ansible all -m ansible.builtin.service -a 'name=x state=restarted'",
    "kubectl apply -f x.yaml",
    "kubectl -n prod delete pod web",
    "kubectl --context=prod scale deploy/web --replicas=0",
    "kubectl exec -it web -- sh",
    "kubectl rollout restart deploy/web",
    "kubectl get secret db -o yaml",
    "kubectl get pods,secrets -ojson",
    "helm upgrade --install web ./chart",
    "helm -n prod uninstall web",
    "az role assignment create --assignee x --role Owner",
    "az vm deallocate -g rg -n vm",
    "az group delete --name rg",
    "az rest --method put --url https://x",
    "az keyvault secret show --name db --vault-name v",
    "gh repo delete acme/x --yes",
    "gh api -X PUT orgs/acme/teams/ml/repos/acme/x -f permission=admin",
    "gh api repos/acme/x/collaborators/bob -XPUT",
    "gh api --method=DELETE repos/acme/x",
    "ssh runner-1 sudo reboot",
    "ssh -i key -p 22 root@runner-1 'docker system prune -af'",
    "ssh runner-1 'df -h && docker image prune -a -f'",
    "ssh -o BatchMode=yes runner-1 sudo -n systemctl restart docker",
    "ssh runner-1 'sudo apt-get install -y linux-image-generic'",
    "ssh runner-1 \"bash -c 'rm -rf /data/old'\"",
    "ssh nas 'find /old -type f | xargs -n 1 rm'",
    "ssh runner-1 sudo sed -i s/a/b/ /etc/fstab",
    "ssh jump ssh runner-1 reboot",
    "sudo -iu deploy tofu apply",
    "xargs -n 1 tofu apply",
])
def test_guard_blocks(command):
    assert guard(command) == 2


@pytest.mark.parametrize("command", [
    "tofu plan -out=tfplan",
    "tofu plan -destroy",
    "tofu show -json tfplan",
    "tofu state list",
    "tofu state show x",
    "tofu workspace select dev",
    "tofu fmt -check -recursive && tofu validate",
    "tofu apply -help",
    "terragrunt run --all plan",
    "ansible-playbook site.yml --check --diff",
    "ansible-playbook -CD site.yml",
    "ansible-playbook --syntax-check site.yml",
    "ansible all -m ping",
    "ansible-lint",
    "molecule test",
    "git commit -m 'document tofu apply; and more'",
    "grep -rn 'tofu apply' docs",
    "cat > notes.md <<'EOF'\ntofu apply\nEOF",
    "echo it's fine",
    "kubectl get pods -A",
    "kubectl -n prod get secrets",
    "kubectl get secret db -o name",
    "kubectl logs deploy/web",
    "kubectl apply -f x.yaml --dry-run=server",
    "kubectl rollout status deploy/web",
    "kubectl auth can-i --list",
    "helm list -A",
    "helm upgrade web ./chart --dry-run",
    "az login",
    "az account set -s dev",
    "az vm list -o table",
    "az role assignment list --all",
    "az monitor metrics list-definitions --resource x",
    "az rest --url https://x",
    "gh pr create --title x",
    "gh pr view 3 --json state",
    "gh api graphql -f query=x",
    "gh api orgs/acme/teams",
    "gh api repos/acme/x/issues/1/comments -f body=hi",
    "ssh runner-1",
    "ssh runner-1 'df -h; docker system df -v; systemctl status docker'",
    "ssh gpu-1 'nvidia-smi && dkms status && uname -r'",
    "ssh gpu-1 'dpkg -l | grep nvidia'",
    "ssh gpu-1 sudo journalctl -u docker --since today",
    "ssh gpu-1 apt-get -s upgrade",
    "ssh gpu-1 apt-mark showhold",
    "ssh gpu-1 grep rm /var/log/syslog",
    "rm -rf build",
    "docker system prune",
    "sudo grep apply notes",
])
def test_guard_allows(command):
    assert guard(command) == 0


def test_guard_off_switch_and_bad_input():
    assert guard("tofu apply", PSTACK_INFRA_GUARD="off") == 0
    assert subprocess.run([sys.executable, GUARD], input="junk", text=True).returncode == 0


def plan_gate(plan, *args):
    text = plan if isinstance(plan, str) else json.dumps(plan)
    return subprocess.run([sys.executable, PLAN_GATE, *args], input=text, text=True, capture_output=True)


def fake_plan(actions, **change):
    return {"planned_values": {}, "resource_changes": [
        {"address": "x.y", "change": {"actions": actions, "after": {"password": "hunter2"}, **change}}]}


@pytest.mark.parametrize("actions,no_destroy,no_changes", [
    (["no-op"], 0, 0), (["read"], 0, 0), (["create"], 0, 1), (["update"], 0, 1),
    (["delete"], 1, 1), (["delete", "create"], 1, 1), (["create", "delete"], 1, 1),
    (["forget"], 1, 1), (["something-new"], 1, 1),
])
def test_plan_gate_actions(actions, no_destroy, no_changes):
    result = plan_gate(fake_plan(actions))
    assert result.returncode == no_destroy
    assert "hunter2" not in result.stdout + result.stderr
    assert plan_gate(fake_plan(actions), "--expect", "no-changes").returncode == no_changes


def test_plan_gate_allow_is_exact():
    assert plan_gate(fake_plan(["delete"]), "--allow", "x.y").returncode == 0
    assert plan_gate(fake_plan(["delete"]), "--allow", "x").returncode == 1


@pytest.mark.parametrize("kind", [
    "azurerm_role_assignment", "azuread_group_member", "azuread_directory_role_assignment", "github_team_repository",
    "github_membership", "github_repository_collaborator", "github_actions_organization_secret", "aws_iam_role_policy",
    "google_project_iam_member", "azurerm_key_vault_access_policy", "kubernetes_cluster_role_binding",
])
def test_plan_gate_flags_new_access(kind):
    plan = fake_plan(["create"])
    plan["resource_changes"][0]["type"] = kind
    result = plan_gate(plan)
    assert result.returncode == 1 and "changes access" in result.stdout
    assert plan_gate(plan, "--allow", "x.y").returncode == 0


@pytest.mark.parametrize("kind", ["azurerm_linux_virtual_machine", "github_repository", "azurerm_resource_group"])
def test_plan_gate_ignores_ordinary_creates(kind):
    plan = fake_plan(["create"])
    plan["resource_changes"][0]["type"] = kind
    assert plan_gate(plan).returncode == 0


def test_plan_gate_rejects_non_plans():
    assert plan_gate("").returncode == 2
    assert plan_gate({"values": {}}).returncode == 2
    assert plan_gate({"planned_values": {}, "errored": True}).returncode == 2


@pytest.mark.skipif(not shutil.which("tofu"), reason="tofu not installed")
def test_plan_gate_on_real_plans(tmp_path):
    main = tmp_path / "main.tf"
    main.write_text((ROOT / "examples/opentofu/main.tf").read_text())

    def tofu(*args):
        done = subprocess.run(["tofu", *args], cwd=tmp_path, text=True, capture_output=True)
        assert done.returncode == 0, done.stderr
        return done.stdout

    def gate(*args):
        tofu("plan", "-out=p")
        return plan_gate(tofu("show", "-json", "p"), *args)

    tofu("init")
    assert gate().returncode == 0
    assert gate("--expect", "no-changes").returncode == 1
    tofu("apply", "-auto-approve")
    assert gate("--expect", "no-changes").returncode == 0

    renamed = main.read_text().replace('"service"', '"app"')
    main.write_text(renamed)
    assert gate().returncode == 1
    main.write_text(renamed + "\nmoved {\n  from = terraform_data.service\n  to   = terraform_data.app\n}\n")
    result = gate("--expect", "no-changes")
    assert result.returncode == 0 and "move" in result.stdout


def recap_gate(text):
    return subprocess.run([sys.executable, RECAP_GATE], input=text, text=True, capture_output=True).returncode


def test_recap_gate():
    head = "PLAY RECAP ****\n"
    assert recap_gate(head + "a : ok=2 changed=0 unreachable=0 failed=0\n") == 0
    assert recap_gate(head + "\x1b[33ma\x1b[0m : ok=2 \x1b[33mchanged=1\x1b[0m unreachable=0 failed=0\n") == 1
    assert recap_gate(head + "a : ok=0 changed=0 unreachable=1 failed=0\n") == 1
    assert recap_gate(head) == 2
    assert recap_gate("") == 2


@pytest.mark.skipif(not shutil.which("ansible-playbook"), reason="ansible not installed")
def test_recap_gate_on_real_runs(tmp_path):
    def run():
        return subprocess.run(["ansible-playbook", ROOT / "examples/ansible/site.yml", "-i", "localhost,",
                               "-e", f"app_dir={tmp_path}/app"], text=True, capture_output=True).stdout
    assert recap_gate(run()) == 1
    assert recap_gate(run()) == 0


def test_overrides_never_permit_an_apply():
    mode = (ROOT / "skills/poteto-mode/SKILL.md").read_text()
    assert mode.index("**Infra is stricter.**") < mode.index("**Session overrides:**")
    assert "Never apply, destroy" in (ROOT / "skills/poteto-mode/worker.md").read_text()


def test_playbooks_exist_and_readme_links_resolve():
    for name in ("infra-change", "state-refactor", "drift", "incident", "landscape"):
        assert (ROOT / f"skills/poteto-mode/playbooks/{name}.md").exists()
    readme = (ROOT / "README.md").read_text()
    for link in re.findall(r"\]\(\./([^)]+)\)", readme) + re.findall(r'(?:src|srcset)="([^"]+)"', readme):
        assert (ROOT / link).exists(), link


INFRA_SKILLS = ["infra-safety", "infra-autopilot", "infra-advice", "infra-docs", "opentofu", "ansible", "system-config", "ci-runners",
                "gpu-hosts", "access-management", "security-controls"]


@pytest.mark.parametrize("name", INFRA_SKILLS)
def test_skills_are_valid_routed_and_linked(name):
    path = ROOT / "skills" / name / "SKILL.md"
    text = path.read_text()
    front = yaml.safe_load(text.split("---")[1])
    assert front["name"] == name and 0 < len(front["description"]) <= 1024
    assert f"**{name}**" in (ROOT / "skills/poteto-mode/SKILL.md").read_text()
    for link in re.findall(r"\]\((\.[^)]+)\)", text):
        assert (path.parent / link).exists(), link
    for other in re.findall(r"\*\*([a-z]+(?:-[a-z]+)+)\*\*", text):
        assert (ROOT / "skills" / other).is_dir(), other


CHECK_MATRIX = ROOT / "skills/access-management/scripts/check-matrix"


def matrix(tmp_path, text):
    path = tmp_path / "m.yaml"
    path.write_text(text)
    return subprocess.run([sys.executable, CHECK_MATRIX, path, "--today", "2027-01-15"], text=True, capture_output=True)


def test_example_matrix_passes():
    assert subprocess.run([sys.executable, CHECK_MATRIX, ROOT / "examples/access/matrix.yaml"]).returncode == 0


@pytest.mark.parametrize("grant,code", [
    ("azure: [{scope: rg-a, role: Contributor}]", 0),
    ("azure: [{scope: rg-a, role: Owner}]", 1),
    ("azure: [{scope: rg-a, role: ' owner '}]", 1),
    ("azure: [{scope: /subscriptions/abc, role: Contributor}]", 1),
    ("azure: [{scope: /subscriptions/abc, role: Reader}]", 0),
    ("azure: [{scope: /subscriptions/abc/resourceGroups/rg-a, role: Contributor}]", 0),
    ("azure: [{role: Contributor}]", 1),
    ("azure: [{scope: rg-a, role: Contributor, temporary: true}]", 1),
    ("azure: [{scope: rg-a, role: Contributor, expires: 2027-01-15}]", 0),
    ("azure: [{scope: rg-a, role: Contributor, expires: 2027-01-14}]", 1),
    ("azure: [{scope: rg-a, role: Contributor, expires: soon}]", 1),
    ("azure: [{scope: rg-a, role: Contributor, user: bob}]", 1),
    ("github: [{repo: x, permission: push}]", 0),
    ("github: [{repo: x, permission: write}]", 1),
    ("github: [{repo: x, permission: admin}]", 1),
    ("github: [{repo: x, permission: admin, reason: owns it}]", 0),
    ("gcp: [{project: x, role: owner}]", 1),
])
def test_matrix_rules(tmp_path, grant, code):
    assert matrix(tmp_path, "teams:\n  ml:\n    " + grant).returncode == code


def test_matrix_rejects_unusable_files(tmp_path):
    assert matrix(tmp_path, "").returncode == 2
    assert matrix(tmp_path, "teams: {a: {}, a: {}}").returncode == 2


CLEANUP = ROOT / "skills/ci-runners/scripts/runner-cleanup"


def cleanup(tmp_path, *args, before=90, after=50, busy=False):
    """Run with fake df, docker and pgrep. Returns the exit code and the docker calls."""
    log = tmp_path / "docker.log"
    log.write_text("")
    fakes = {
        "docker": f'echo "$*" >> {log}',
        "df": f'if grep -q "image prune" {log}; then n={after}; else n={before}; fi; printf "Use%%\\n %s%%\\n" "$n"',
        "pgrep": "echo 999999" if busy else "exit 1",
    }
    for name, body in fakes.items():
        (tmp_path / name).write_text(f"#!/bin/sh\n{body}\n")
        (tmp_path / name).chmod(0o755)
    env = {**os.environ, "PATH": f"{tmp_path}:{os.environ['PATH']}"}
    code = subprocess.run([CLEANUP, "--path", tmp_path, *args], env=env, capture_output=True).returncode
    return code, log.read_text().splitlines()


def test_cleanup_only_acts_when_it_should(tmp_path):
    assert cleanup(tmp_path, "--apply", before=79) == (0, [])
    assert cleanup(tmp_path, "--apply", busy=True) == (1, [])
    assert cleanup(tmp_path) == (1, ["system df"])
    code, calls = cleanup(tmp_path, "--apply")
    assert code == 0 and len(calls) == 2
    assert not any("volume" in call or "system prune" in call for call in calls)
    assert cleanup(tmp_path, "--apply", after=85)[0] == 1


@pytest.mark.parametrize("args", [["--threshold", "0"], ["--threshold", "100"], ["--threshold"],
                                  ["--older-than", "0h"], ["--older-than", "7 days"], ["--nope"]])
def test_cleanup_rejects_bad_options(tmp_path, args):
    assert cleanup(tmp_path, "--apply", *args) == (2, [])


# Autopilot: what a human listed runs, everything else stays blocked.

def autopilot(config, command, cwd, tool="Bash", **data):
    payload = {"tool_name": tool, "tool_input": {"command": command, **data} if tool == "Bash" else data, "cwd": str(cwd)}
    clean = {k: v for k, v in os.environ.items() if k != "PSTACK_INFRA_GUARD"}
    return subprocess.run([sys.executable, GUARD], input=json.dumps(payload), text=True, capture_output=True,
                          env={**clean, "PSTACK_INFRA_CONFIG": str(config)})


def write_policy(config, **policy):
    config.mkdir(exist_ok=True)
    (config / "autopilot.json").write_text(json.dumps({"max_per_day": 5, **policy}))


@pytest.mark.skipif(not shutil.which("tofu"), reason="tofu not installed")
def test_autopilot_applies_only_harmless_plans_in_listed_directories(tmp_path):
    config, dev, prod = tmp_path / "config", tmp_path / "dev", tmp_path / "prod"
    for folder in (dev, prod):
        folder.mkdir()
        (folder / "main.tf").write_text((ROOT / "examples/opentofu/main.tf").read_text())

    def tofu(folder, *args):
        done = subprocess.run(["tofu", *args], cwd=folder, text=True, capture_output=True)
        assert done.returncode == 0, done.stderr

    for folder in (dev, prod):
        tofu(folder, "init")
        tofu(folder, "plan", "-out=p")

    assert autopilot(config, "tofu apply p", dev).returncode == 2  # no policy, so off
    write_policy(config, tofu_apply=[{"dir": str(dev)}])
    assert autopilot(config, "tofu apply p", dev).returncode == 0
    assert autopilot(config, f"tofu -chdir={dev} apply -input=false p", tmp_path).returncode == 0
    assert len((config / "autopilot.log").read_text().splitlines()) == 2

    for command, cwd in [("tofu apply p", prod), (f"tofu -chdir={prod} apply p", dev), ("tofu apply", dev),
                         ("tofu apply -auto-approve", dev), ("tofu apply missing", dev), ("tofu apply p && echo ok", dev),
                         ("tofu apply p; tofu destroy", dev), ("X=1 tofu apply p", dev), ("tofu apply $PLAN", dev),
                         ("tofu apply -target=x p", dev), ("tofu destroy", dev), ("tofu state rm x", dev),
                         ("sudo tofu apply p", dev), ("bash -c 'tofu apply p'", dev)]:
        assert autopilot(config, command, cwd).returncode == 2, command

    tofu(dev, "apply", "p")
    text = (dev / "main.tf").read_text()
    (dev / "main.tf").write_text(text.replace('["api", "worker"]', '["api"]'))
    tofu(dev, "plan", "-out=p")
    blocked = autopilot(config, "tofu apply p", dev)
    assert blocked.returncode == 2 and "destroy" in blocked.stderr

    (dev / "main.tf").write_text(text.replace('["api", "worker"]', '["api", "worker", "cron"]'))
    tofu(dev, "plan", "-out=p")
    assert autopilot(config, "tofu apply p", dev).returncode == 0
    tofu(dev, "workspace", "new", "other")
    tofu(dev, "workspace", "select", "default")
    blocked = autopilot(config, "tofu apply p", dev)
    assert blocked.returncode == 2 and "other" in blocked.stderr


@pytest.fixture
def checkout(tmp_path):
    repo = tmp_path / "repo"
    repo.mkdir()

    def git(*args):
        subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@example.com", *args], cwd=repo, check=True, capture_output=True)

    git("init", "-b", "main")
    (repo / "clean.yml").write_text("- hosts: runners\n")
    git("add", "-A")
    git("commit", "-m", "x")
    git("update-ref", "refs/remotes/origin/main", "HEAD")
    return repo, git


CLEAN = "ansible-playbook -i dev clean.yml --limit runners"


def test_autopilot_runs_listed_commands_from_merged_code(tmp_path, checkout):
    config = tmp_path / "config"
    repo, git = checkout
    write_policy(config, commands=[{"dir": str(repo), "run": CLEAN}])
    assert autopilot(config, CLEAN, repo).returncode == 0
    assert autopilot(config, CLEAN.replace("runners", "all"), repo).returncode == 2
    assert autopilot(config, CLEAN + " -e x=1", repo).returncode == 2
    assert autopilot(config, CLEAN, tmp_path).returncode == 2
    (repo / "clean.yml").write_text("- hosts: all\n")
    assert autopilot(config, CLEAN, repo).returncode == 2
    git("commit", "-am", "not merged")
    assert autopilot(config, CLEAN, repo).returncode == 2


@pytest.mark.parametrize("command", [
    "ssh nas rm -rf /data", "ssh gpu-1 'sudo apt-get install linux-image-generic'", "ssh gpu-1 sudo dkms install x",
    "kubectl delete pod x", "helm uninstall web", "az vm delete -n x", "gh repo delete acme/x --yes",
    "tofu destroy", "tofu state rm x", "ssh runner-1 docker system prune -af --volumes", "ssh h sudo userdel bob",
])
def test_some_commands_never_run_on_autopilot(tmp_path, checkout, command):
    config = tmp_path / "config"
    write_policy(config, commands=[{"dir": str(checkout[0]), "run": command}])
    assert autopilot(config, command, checkout[0]).returncode == 2


def test_autopilot_stop_limit_and_bad_policy(tmp_path, checkout):
    config, repo = tmp_path / "config", checkout[0]
    entry = [{"dir": str(repo), "run": CLEAN}]
    write_policy(config, max_per_day=1, commands=entry)
    assert autopilot(config, CLEAN, repo).returncode == 0
    assert "limit" in autopilot(config, CLEAN, repo).stderr
    write_policy(config, commands=entry)
    (config / "STOP").touch()
    assert "stopped" in autopilot(config, CLEAN, repo).stderr
    (config / "STOP").unlink()
    assert autopilot(config, CLEAN, repo).returncode == 0
    for bad in ("{", "[]", "{}", '{"max_per_day": "9"}', '{"max_per_day": 5, "everything": true}',
                '{"max_per_day": 5, "commands": [{"run": "x"}]}'):
        (config / "autopilot.json").write_text(bad)
        assert "not a valid policy" in autopilot(config, CLEAN, repo).stderr, bad


def test_only_a_human_changes_the_policy(tmp_path):
    config = tmp_path / "pstack-infra"
    write_policy(config)
    policy = config / "autopilot.json"
    for command in (f"echo x > {policy}", f"rm {config}/STOP", f"sed -i s/5/99/ {policy}", f"cp a {policy}", f"rm {config}/autopilot.log",
                    f"cat {policy} | tee {policy}", "export PSTACK_INFRA_CONFIG=/tmp/x"):
        assert autopilot(config, command, tmp_path).returncode == 2, command
    for command in (f"cat {policy}", f"jq . {policy}", f"tail {config}/autopilot.log", f"touch {config}/STOP"):
        assert autopilot(config, command, tmp_path).returncode == 0, command
    for tool in ("Write", "Edit"):
        assert autopilot(config, "", tmp_path, tool, file_path=str(policy)).returncode == 2
        assert autopilot(config, "", tmp_path, tool, file_path=str(config / "context.md")).returncode == 0
        assert autopilot(config, "", tmp_path, tool, file_path=str(tmp_path / "main.tf")).returncode == 0


def test_example_policy_is_valid(tmp_path, checkout):
    example = json.loads((ROOT / "skills/infra-autopilot/templates/autopilot.example.json").read_text())
    config = tmp_path / "config"
    write_policy(config, **example)
    assert "not in the policy" in autopilot(config, CLEAN, checkout[0]).stderr
