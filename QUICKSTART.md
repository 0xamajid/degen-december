# ⚡ Quick Start Cheat Sheet

## Download & Setup (5 Minuten)

```bash
# 1. Projekt entpacken
unzip degen-december-package.zip
cd degen-december

# 2. Virtual Environment
python3 -m venv venv
source venv/bin/activate          # Mac/Linux
# ODER
venv\Scripts\activate             # Windows

# 3. Dependencies
pip install -r requirements.txt

# 4. API Key eintragen
cp .env.template .env
# Öffne .env und füge ein:
# ANTHROPIC_API_KEY=sk-ant-api03-...

# 5. Wallets generieren
python3 blockchain/wallet_manager.py

# 6. Test starten
python3 test_trade.py
```

---

## Wichtige Commands

```bash
# Test mit echten Claude API Calls
python3 test_trade.py

# Test im Mock-Mode (ohne API Key)
# In .env: ANTHROPIC_API_KEY auskommentieren (#)
python3 test_trade.py

# Wallets anzeigen
python3 -c "from blockchain.wallet_manager import WalletManager; \
  wm = WalletManager(); \
  [print(f'{w[\"agent_id\"]}: {w[\"address\"]}') for w in wm.load_wallets()]"

# Agent-Roster anzeigen
python3 agents/personalities.py

# Mock Trading Engine testen
python3 blockchain/gmx_client.py

# Price Feed testen
python3 data/price_feeds.py
```

---

## Dateien-Übersicht

```
degen-december/
├── .env                    # API Keys (nicht committen!)
├── wallets/                # Verschlüsselte Wallets (nicht committen!)
│   └── encrypted_keys.json
│
├── agents/
│   ├── personalities.py    # 7 Agent-Profile
│   └── decision_engine.py  # Claude Agent SDK
│
├── blockchain/
│   ├── wallet_manager.py   # Wallet-Verwaltung
│   └── gmx_client.py       # Mock Trading Engine
│
├── data/
│   └── price_feeds.py      # CoinGecko/Demo Preise
│
├── test_trade.py           # END-TO-END TEST ⭐
├── README.md               # Vollständige Doku
└── LOKALES_SETUP.md        # Setup-Anleitung
```

---

## Kosten (Claude API)

**Pro Test-Durchlauf:**
- 7 API Calls (1 pro Agent)
- ~500 tokens Input pro Call = 3,500 tokens
- ~200 tokens Output pro Call = 1,400 tokens
- **Kosten: ~$0.02 pro Durchlauf**

**Rate Limits (Free Tier):**
- 50 Requests/Tag
- 5 Requests/Minute
- → Max 7 Durchläufe/Tag

---

## Typische Probleme

| Problem | Lösung |
|---------|--------|
| `ModuleNotFoundError` | Virtual Environment aktivieren! |
| `ANTHROPIC_API_KEY fehlt` | In .env eintragen ohne `#` |
| Rate Limit Error | 1 Minute warten oder Mock-Mode |
| `No wallets found` | `python3 blockchain/wallet_manager.py` |

---

## Nächste Schritte nach Phase 1

✅ **Phase 1 abgeschlossen** - Lokales Mock Trading  
⬜ Phase 2 - FastAPI Backend  
⬜ Phase 3 - Firestore Datenbank  
⬜ Phase 4 - Web Dashboard  
⬜ Phase 5 - Production Deployment  
⬜ Phase 6 - Tägliches Scheduling (1.-24. Dez)

---

**Support:** Siehe LOKALES_SETUP.md für Details
