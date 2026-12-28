#!/bin/bash

cd "$(dirname "$0")"

VENV=venv

# 1. Utwórz venv, jeśli nie istnieje
if [ ! -d "$VENV" ]; then
    echo "[1/4] Tworzę środowisko wirtualne..."
    python3 -m venv "$VENV"
fi

# 2. Zainstaluj zależności (używamy pip z venv — bez aktywacji)
echo "[2/4] Instaluję zależności..."
"$VENV/bin/pip" install -q -r requirements.txt

# 3. Zainicjalizuj bazę, jeśli nie istnieje
if [ ! -f "vulnapp.db" ]; then
    echo "[3/4] Inicjalizuję bazę danych..."
    "$VENV/bin/python" init_db.py
fi

# 4. Uruchom aplikację (używamy python z venv — bez aktywacji)
echo "[4/4] Uruchamiam VulnApp na http://localhost:5000"
"$VENV/bin/python" app.py