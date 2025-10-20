#!/bin/bash

echo "=================================="
echo "🎮 DEGEN DECEMBER - Setup"
echo "=================================="

# Check Python Version
python_version=$(python3 --version 2>&1 | awk '{print $2}')
echo "Python Version: $python_version"

# Create Virtual Environment
echo -e "\n[1/4] Erstelle Virtual Environment..."
python3 -m venv venv
source venv/bin/activate

# Install Dependencies
echo -e "\n[2/4] Installiere Dependencies..."
pip install --upgrade pip
pip install -r requirements.txt

# Setup .env
echo -e "\n[3/4] Setup .env Datei..."
if [ ! -f .env ]; then
    cp .env.template .env
    echo "✅ .env erstellt - bitte API Keys eintragen!"
else
    echo "⚠️  .env existiert bereits"
fi

# Generate Wallets
echo -e "\n[4/4] Generiere Test-Wallets..."
python3 blockchain/wallet_manager.py

echo -e "\n=================================="
echo "✅ Setup abgeschlossen!"
echo "=================================="
echo -e "\nNächste Schritte:"
echo "1. Trage ANTHROPIC_API_KEY in .env ein"
echo "2. Führe Test aus: python3 test_trade.py"
echo "=================================="
