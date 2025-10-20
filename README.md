# Degen December - AI Trading Adventskalender

**Phase 1: Mock Trading Engine (Lokales Setup)**

Trading-Simulation mit 7 AI-Agents, die via Claude API Entscheidungen treffen und auf einem Mock GMX v2 System handeln.

## 🎯 Features

- ✅ 7 verschiedene Agent-Persönlichkeiten (Conservative → Aggressive)
- ✅ Claude API Integration für Trading-Entscheidungen
- ✅ Mock GMX v2 Perpetual Futures Engine
- ✅ Verschlüsselte Wallet-Verwaltung
- ✅ Echtzeit Preisdaten (CoinGecko / Demo Mode)
- ✅ PnL-Berechnung mit Hebel, Fees & Slippage

## 📁 Projekt-Struktur

```
degen-december/
├── agents/
│   ├── personalities.py      # 7 Agent-Profile
│   └── decision_engine.py    # Claude API Integration
├── blockchain/
│   ├── wallet_manager.py     # Wallet-Generierung
│   └── gmx_client.py          # Mock Trading Engine
├── data/
│   └── price_feeds.py         # CoinGecko Preisdaten
├── test_trade.py              # End-to-End Test
├── requirements.txt
└── .env.template
```

## 🚀 Quick Start

### 1. Installation

```bash
# Projekt klonen
git clone <repo-url>
cd degen-december

# Virtual Environment
python3 -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Dependencies
pip install -r requirements.txt
```

### 2. Configuration

```bash
# .env erstellen
cp .env.template .env

# API Key eintragen (optional für Mock-Mode)
# ANTHROPIC_API_KEY=sk-ant-...
```

### 3. Wallet Setup

```bash
# Generiert 7 verschlüsselte Test-Wallets
python3 blockchain/wallet_manager.py
```

**Output:** `wallets/encrypted_keys.json` (nicht in Git!)

### 4. Test Durchlauf

```bash
# Führt vollständigen Trading-Zyklus aus
python3 test_trade.py
```

**Ablauf:**
1. Lädt 7 Wallets
2. Holt Market-Daten
3. Agents treffen Entscheidungen (Claude API oder Mock)
4. Trades werden ausgeführt
5. Preisbewegung simuliert
6. Positionen geschlossen → PnL berechnet

## 🤖 Die 7 Agents

| Agent | Persönlichkeit | Risk | Style | Hebel |
|-------|---------------|------|-------|-------|
| **Conservative Carl** | Vorsichtig, Trend-Following | Low | Trend Follower | 1-2x |
| **Aggressive Alice** | Risikofreudig, Scalper | High | Scalper | 3-5x |
| **Contrarian Chris** | Gegen die Masse | Medium | Contrarian | 2-3x |
| **Technical Tim** | Technische Analyse | Medium | Trend Follower | 2-3x |
| **YOLO Yara** | All-in Mentalität | Very High | Scalper | 5x |
| **Patient Pete** | Geduldig, selektiv | Low | HODL | 1-2x |
| **Balanced Bob** | Ausgewogen | Medium | Balanced | 2-3x |

## 📊 Beispiel Output

```
🎮 DEGEN DECEMBER - END-TO-END TEST
===================================================================

[1/5] Initialisiere Komponenten...
✅ 7 Wallets geladen
✅ Trading Engine bereit (Balance: $10.0 pro Agent)
✅ Price Feed bereit (Demo Mode)

[2/5] Hole Market Daten...
📊 ETH Preis: $3,025.45
   7d Trend: bullish (+8.5%)
   Volatilität: 4.2%

[3/5] Agents treffen Trading-Entscheidungen...
🤖 Conservative Carl (agent_1)
   Decision: LONG
   Leverage: 1x
   Size: $5.00
   Reasoning: Klarer Aufwärtstrend bei niedriger Volatilität

[...]

📊 FINAL RESULTS
===================================================================
Rank   Agent                 Initial      Final        PnL          ROI
----------------------------------------------------------------------
1      YOLO Yara            $10.00       $11.85       $+1.85       +18.5%
2      Aggressive Alice     $10.00       $11.20       $+1.20       +12.0%
3      Balanced Bob         $10.00       $10.45       $+0.45       +4.5%
4      Conservative Carl    $10.00       $10.15       $+0.15       +1.5%
5      Technical Tim        $10.00       $9.90        $-0.10       -1.0%
6      Patient Pete         $10.00       $10.00       $+0.00       +0.0%
7      Contrarian Chris     $10.00       $8.75        $-1.25       -12.5%
----------------------------------------------------------------------
TOTAL                        $70.00       $72.30       $+2.30

✅ End-to-End Test abgeschlossen!
```

## 🔐 Sicherheit

- **Private Keys:** AES-256 verschlüsselt in `wallets/encrypted_keys.json`
- **Encryption Key:** In `.env` (nie committen!)
- **.gitignore:** Schützt `.env`, `wallets/` und API Keys

## ⚙️ Konfiguration

### .env Variablen

```bash
# API Keys
ANTHROPIC_API_KEY=sk-ant-...        # Für echte Claude Decisions
COINGECKO_API_KEY=optional          # Pro Tier (optional)

# Encryption
WALLET_ENCRYPTION_KEY=auto-generated

# Trading
INITIAL_BALANCE=10.0
MAX_LEVERAGE=5
TRADING_FEE=0.001    # 0.1%
SLIPPAGE=0.005       # 0.5%

# Mode
MOCK_MODE=true
```

## 🧪 Testing ohne Claude API

Mock-Mode nutzt fake Decisions basierend auf Agent-Persönlichkeiten:

```python
# In test_trade.py wird automatisch erkannt ob API Key vorhanden
if os.getenv('ANTHROPIC_API_KEY'):
    # Echte Claude Decisions
else:
    # Mock Decisions
```

## 🛠️ Entwicklung

### Eigene Agents hinzufügen

`agents/personalities.py`:
```python
'agent_8': AgentPersonality(
    agent_id='agent_8',
    name='Your Name',
    risk_profile='moderate',
    trading_style='scalper',
    personality='Deine Beschreibung...',
    max_position_size_pct=0.7,
    preferred_leverage=3
)
```

### Mock Engine erweitern

`blockchain/gmx_client.py`:
- Liquidation Logic hinzufügen
- Stop-Loss / Take-Profit
- Multiple Positionen gleichzeitig

## 🚧 Roadmap (Phase 2+)

- [ ] FastAPI Backend
- [ ] Firestore Database
- [ ] Echtes GMX v2 Mainnet (Mini-Kapital)
- [ ] Web Dashboard
- [ ] Telegram Notifications
- [ ] Google Cloud Deployment
- [ ] Tägliches Scheduling (1.-24. Dez)

## ⚠️ Disclaimer

**Dies ist ein Lernprojekt!**
- Keine Finanzberatung
- Mock-Trades haben keine realen Konsequenzen
- Bei Mainnet-Nutzung: Nur Geld einsetzen das du verlieren kannst

## 📝 License

MIT License - Do whatever you want!

---

**Built with ❤️ and Claude 4 Sonnet**
