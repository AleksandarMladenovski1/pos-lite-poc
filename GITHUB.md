# GitHub — POS Lite (p2)

This folder is its **own Git repository** (not the parent `ace/` folder).

## Ignored locally (not pushed)

- `docs/developer-guide.html`
- `.venv/`, `.env`, `*.db`, `.pytest_cache/`

## First-time setup

```powershell
cd p2
git init
git add .
git status
git commit -m "Initial commit: POS Lite POC"
```

## Create GitHub repo & push

1. On GitHub: **New repository** → name e.g. `pos-lite-poc` → empty (no auto README).
2. Then:

```powershell
git remote add origin https://github.com/YOUR_USER/pos-lite-poc.git
git branch -M main
git push -u origin main
```
