# POS Lite — Inventory & Sales Management POC

**Point-of-sale checkout, real-time stock tracking, and admin analytics** — a lightweight ERP-lite for small retail and shop admin.

![POS Lite dashboard — sales KPIs and low-stock alerts](screenshot.png)

> Flask + SQLite POC with Admin / Cashier roles, product catalog, atomic checkout with stock deduction, sales history, and low-stock warnings.

## Quick start (Windows)

1. **install.bat** — setup
2. **start.bat** — http://localhost:5002
3. **stop.bat** — stop server

## Install (PowerShell)

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
copy .env.example .env
python run.py
```

Open **http://localhost:5002** · [User manual](docs/user-manual.html) · [Future plan](future-plan.html)

## Demo logins

| Role    | Email             | Password    |
|---------|-------------------|-------------|
| Admin   | admin@pos.local   | admin123    |
| Cashier | cashier@pos.local | cashier123 |

## Test

```powershell
pytest tests/ -v
```

## Features

- Product catalog with categories and low-stock badges
- POS checkout with cart and automatic stock deduction
- Admin dashboard (sales today, transactions, low-stock table)
- Sales history and HTML user manual
