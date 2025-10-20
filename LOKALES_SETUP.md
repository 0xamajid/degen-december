# 🚀 Lokales Setup - Degen December auf deinem PC

## Schritt 1: Projekt herunterladen

### Option A: Von Claude Code Computer
```bash
# Erstelle ZIP (ohne sensible Daten)
cd /home/claude
zip -r degen-december.zip degen-december/ \
  -x "degen-december/wallets/*" \
  -x "degen-december/.env"

# Download über Browser:
# File wird in /home/claude/degen-december.zip gespeichert
```

### Option B: Manuell Files kopieren
Kopiere alle Files aus diesem Chat in einen lokalen Ordner `degen-december/`

---

## Schritt 2: Python Setup

### Windows
```powershell
# Python 3.10+ installieren von python.org
python --version  # Check: >= 3.10

# In Projekt-Ordner navigieren
cd C:\Users\DeinName\degen-december

# Virtual Environment
python -m venv venv
venv\Scripts\activate

# Dependencies
pip install -r requirements.txt
```

### Mac/Linux
```bash
# Python Check
python3 --version  # >= 3.10

cd ~/degen-december

# Virtual Environment
python3 -m venv venv
source venv/bin/activate

# Dependencies
pip install -r requirements.txt
```

---

## Schritt 3: Anthropic API Key

1. **API Key holen:**
   - Gehe zu: https://console.anthropic.com/settings/keys
   - Klicke "Create Key"
   - Kopiere den Key (beginnt mit `sk-ant-...`)

2. **In .env eintragen:**
```bash
# .env erstellen (falls nicht vorhanden)
cp .env.template .env

# Öffne .env in Editor und füge ein:
ANTHROPIC_API_KEY=sk-ant-api03-dein_echter_key_hier
```

**Wichtig:** Committe niemals die .env mit echtem Key!

---

## Schritt 4: Wallets generieren

```bash
# Generiert 7 verschlüsselte Test-Wallets
python3 blockchain/wallet_manager.py

# Output:
# ✅ Wallet 1: 0x27F01...
# ✅ Wallet 2: 0x0Ff23...
# ...
# 💾 Wallets gespeichert in: wallets/encrypted_keys.json
```

---

## Schritt 5: Test durchführen

```bash
python3 test_trade.py
```

**Was passiert:**
1. Lädt 7 Wallets
2. Holt ETH-Preisdaten (Demo Mode)
3. **Jeder Agent ruft Claude API** für Trading-Entscheidung
4. Trades werden auf Mock-Engine ausgeführt
5. Positionen geschlossen & PnL berechnet

**Erwarteter Output:**
```
🎮 DEGEN DECEMBER - END-TO-END TEST
===================================================================

[1/5] Initialisiere Komponenten...
✅ 7 Wallets geladen
✅ Trading Engine bereit (Balance: $10.0 pro Agent)
✅ Price Feed bereit (Demo Mode)
✅ Claude Decision Engine bereit  ← Echter API Call!

[2/5] Hole Market Daten...
📊 ETH Preis: $3,025.45
   7d Trend: bullish (+8.5%)

[3/5] Agents treffen Trading-Entscheidungen...

🤖 Conservative Carl (agent_1)
   Decision: LONG
   Leverage: 1x
   Size: $5.00
   Reasoning: Clear uptrend with low volatility justifies conservative long

🤖 Aggressive Alice (agent_2)
   Decision: LONG
   Leverage: 5x
   Size: $8.00
   Reasoning: Strong momentum, maximum leverage for big gains
[...]

📊 FINAL RESULTS
===================================================================
Rank   Agent                 Initial      Final        PnL          ROI
----------------------------------------------------------------------
1      YOLO Yara            $10.00       $11.85       $+1.85       +18.5%
[...]
```

---

## Troubleshooting

### "ModuleNotFoundError: No module named 'web3'"
```bash
# Virtual Environment aktivieren vergessen!
source venv/bin/activate  # Mac/Linux
venv\Scripts\activate     # Windows

pip install -r requirements.txt
```

### "ANTHROPIC_API_KEY fehlt"
```bash
# .env prüfen
cat .env  # Mac/Linux
type .env # Windows

# Key muss auskommentiert sein:
ANTHROPIC_API_KEY=sk-ant-...  # Nicht # davor!
```

### "Rate Limit" Fehler
Claude API Free Tier Limits:
- 50 Anfragen / Tag
- 5 Anfragen / Minute

Bei 7 Agents = 7 API Calls pro Test-Durchlauf.

**Lösung:** Warte 1 Minute oder nutze Mock-Mode:
```bash
# In .env auskommentieren:
# ANTHROPIC_API_KEY=...
```

### Wallets neu generieren
```bash
# Löscht alte Wallets
rm -rf wallets/
python3 blockchain/wallet_manager.py
```

---

## 🎯 Nächste Schritte

### Mit echten Preisdaten testen
In `data/price_feeds.py`:
```python
# Zeile anpassen:
feed = PriceFeed(use_demo_mode=False)  # ← Echter CoinGecko API
```

### Eigene Agent-Persönlichkeit hinzufügen
In `agents/personalities.py` einen 8. Agent definieren.

### Mehrere Test-Durchläufe
```bash
# 5x hintereinander
for i in {1..5}; do 
  echo "=== Run $i ==="
  python3 test_trade.py
  sleep 60  # Warte 1min (Rate Limit)
done
```

---

## 💾 Git Setup (optional)

```bash
git init
git add .
git commit -m "Initial commit - Phase 1 Mock Engine"

# NIEMALS committen:
# - .env (steht in .gitignore)
# - wallets/*.json (steht in .gitignore)
```

---

## ✅ Erfolgs-Checklist

- [ ] Python 3.10+ installiert
- [ ] Virtual Environment aktiviert
- [ ] Dependencies installiert (`pip list` zeigt web3, anthropic, etc.)
- [ ] .env mit ANTHROPIC_API_KEY existiert
- [ ] Wallets generiert (7 Stück in `wallets/encrypted_keys.json`)
- [ ] Test läuft durch ohne Errors
- [ ] Claude API wird aufgerufen (nicht Mock-Mode)
- [ ] PnL-Berechnungen korrekt

---

**Bei Problemen:** Poste den kompletten Error-Output!
