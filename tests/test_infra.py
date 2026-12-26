import json
import os
import pathlib
import re
import shutil
import subprocess
import sys

import pytest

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
    for name in ("infra-change", "state-refactor", "drift"):
        assert (ROOT / f"skills/poteto-mode/playbooks/{name}.md").exists()
    top = (ROOT / "README.md").read_text().split("<!-- infra:end -->")[0]
    for link in re.findall(r"\]\(\./([^)]+)\)", top):
        assert (ROOT / link).exists(), link
