# Updating from upstream

pstack lives in the `pstack/` folder of [`cursor/plugins`](https://github.com/cursor/plugins). This repo is that folder's history plus the infra changes. It was built from `cursor/plugins` at `3f7f415a`.

`git subtree split` gives the same commit hashes each time, so later updates merge cleanly:

```bash
git clone https://github.com/cursor/plugins /tmp/cursor-plugins
git -C /tmp/cursor-plugins subtree split --prefix=pstack -b pstack-only
git fetch /tmp/cursor-plugins pstack-only
git merge FETCH_HEAD
python3 -m pytest tests
```

Use a full clone. A shallow one changes the hashes.

`README.md` is this repo's own. When it conflicts, keep ours: `git checkout --ours README.md`.

Other upstream files edited here: `.gitignore`, `skills/poteto-mode/SKILL.md`, `skills/poteto-mode/worker.md`, `skills/poteto-help/SKILL.md`, and one adapter line under the title of each skill that uses Cursor names. In a conflict, take upstream's meaning and keep the infra lines. Then reread the Autonomy section of `poteto-mode` for new wording that would permit an apply.
