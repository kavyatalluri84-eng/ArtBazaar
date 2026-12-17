# ArtBazaar

A full-stack handmade crafts marketplace built with React + Vite and Django REST Framework.

## Requirements
- Python 3.10+
- Node.js 18+
- VS Code

## Run on Windows (PowerShell)

### 1. Backend terminal
```powershell
cd backend
py -m venv venv
.\venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python manage.py makemigrations
python manage.py migrate
python manage.py seed_crafts --with-orders
python manage.py runserver 8000
```
If PowerShell blocks activation, run `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass` and activate again.

### 2. Frontend terminal (open a second terminal)
```powershell
cd frontend
npm install
npm run dev
```
Open **http://localhost:3000**.

Backend API: http://localhost:8000/api/

## Demo accounts
- Artisan: `Priya` / `secret123`
- Collector: `Arjun` / `secret123`

You can also register a new account. Choose Collector or Artisan.

## Useful commands
Backend:
```powershell
python manage.py runserver 8000
python manage.py seed_crafts --with-orders
```
Frontend:
```powershell
npm run dev
```

## Main features
- Browse, search, filter and sort crafts
- Craft detail pages with material, dimensions and ratings
- JWT register/login/logout
- Limited Editions visible to authenticated members
- Server-side cart, quantity changes and checkout
- Collector order history and order details
- Artisan craft management, order fulfilment and sales dashboard

## Notes
- The database is SQLite (`db.sqlite3`) and is created by migrations.
- The frontend API base URL is in `frontend/.env`.
- Run both servers at the same time in two terminals.
