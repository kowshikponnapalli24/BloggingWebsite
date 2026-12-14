#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

cd "$ROOT/backend"
if [ ! -d .venv ]; then python3 -m venv .venv; fi
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
python manage.py migrate

echo "Backend dependencies installed and migrations applied."
echo "Create the first admin with: cd backend && source .venv/bin/activate && python manage.py createsuperuser"

cd "$ROOT/frontend"
npm install

echo "Setup complete. Start backend with: cd backend && source .venv/bin/activate && python manage.py runserver"
echo "Start frontend in another terminal with: cd frontend && npm start"
