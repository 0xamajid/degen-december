"""
End-to-End Test: 7 Agents machen je 1 Trade
Vollständiger Trading-Durchlauf vom Setup bis PnL-Berechnung
"""

import os
import sys
from dotenv import load_dotenv

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from blockchain.wallet_manager import WalletManager
from blockchain.gmx_client import MockGMXEngine
from data.price_feeds import PriceFeed
from agents.decision_engine import TradingDecisionEngine
from agents.personalities import AGENT_PERSONALITIES

load_dotenv()


def run_trading_simulation():
    """Führt eine komplette Trading-Simulation durch"""
    
    print("\n" + "="*70)
    print("🎮 DEGEN DECEMBER - END-TO-END TEST")
    print("="*70)
    
    # 1. Setup Components
    print("\n[1/5] Initialisiere Komponenten...")
    
    try:
        wallet_manager = WalletManager()
        wallets = wallet_manager.load_wallets()
        print(f"✅ {len(wallets)} Wallets geladen")
    except FileNotFoundError:
        print("⚠️  Keine Wallets gefunden. Bitte erst wallet_manager.py ausführen!")
        return
    
    # Mock Trading Engine
    engine = MockGMXEngine(trading_fee=0.001, slippage=0.005)
    
    # Setze initiale Balances
    initial_balance = float(os.getenv('INITIAL_BALANCE', 10.0))
    for wallet in wallets:
        engine.set_balance(wallet['agent_id'], initial_balance)
    
    print(f"✅ Trading Engine bereit (Balance: ${initial_balance} pro Agent)")
    
    # Price Feed (Demo Mode für Tests ohne API Limit)
    price_feed = PriceFeed(use_demo_mode=True)
    print("✅ Price Feed bereit (Demo Mode)")
    
    # Decision Engine
    use_claude_api = bool(os.getenv('ANTHROPIC_API_KEY'))
    if use_claude_api:
        decision_engine = TradingDecisionEngine()
        print("✅ Claude Decision Engine bereit")
    else:
        print("⚠️  Kein ANTHROPIC_API_KEY - nutze Mock-Entscheidungen")
        decision_engine = None
    
    # 2. Hole Market Data
    print("\n[2/5] Hole Market Daten...")
    market_data = price_feed.get_market_summary()
    current_price = market_data['eth_price_usd']
    
    print(f"📊 ETH Preis: ${current_price:,.2f}")
    print(f"   7d Trend: {market_data['trend_7d']} ({market_data['change_7d_pct']:+.2f}%)")
    print(f"   Volatilität: {market_data['volatility']:.2f}%")
    
    # 3. Agents treffen Entscheidungen
    print("\n[3/5] Agents treffen Trading-Entscheidungen...")
    print("-" * 70)
    
    results = []
    
    for wallet in wallets:
        agent_id = wallet['agent_id']
        personality = AGENT_PERSONALITIES[agent_id]
        balance = engine.get_balance(agent_id)
        
        print(f"\n🤖 {personality.name} ({agent_id})")
        
        # Get Decision
        if decision_engine:
            decision = decision_engine.make_trade_decision(
                agent_id, market_data, balance
            )
        else:
            # Mock Decision basierend auf Persönlichkeit
            decision = _mock_decision(personality, balance)
        
        print(f"   Decision: {decision['action'].upper()}")
        if decision['action'] != 'neutral':
            print(f"   Leverage: {decision['leverage']}x")
            print(f"   Size: ${decision['size_usd']:.2f}")
        print(f"   Reasoning: {decision['reasoning']}")
        
        results.append({
            'agent_id': agent_id,
            'name': personality.name,
            'decision': decision,
            'initial_balance': balance
        })
    
    # 4. Execute Trades
    print("\n[4/5] Führe Trades aus...")
    print("-" * 70)
    
    for result in results:
        agent_id = result['agent_id']
        decision = result['decision']
        
        if decision['action'] == 'neutral':
            result['position_id'] = None
            result['entry_price'] = None
            continue
        
        try:
            position = engine.open_position(
                agent_id=agent_id,
                side=decision['action'],
                leverage=decision['leverage'],
                size_usd=decision['size_usd'],
                current_price=current_price
            )
            
            result['position_id'] = position['position_id']
            result['entry_price'] = position['entry_price']
            
            print(f"✅ {result['name']}: Position {position['position_id']} opened")
            
        except Exception as e:
            print(f"❌ {result['name']}: Trade failed - {e}")
            result['position_id'] = None
    
    # 5. Simuliere Preisbewegung & Close Positions
    print("\n[5/5] Simuliere Preisbewegung und schließe Positionen...")
    print("-" * 70)
    
    # Simuliere +3% Preis-Bewegung
    new_price = current_price * 1.03
    print(f"\n📈 ETH Preis bewegt sich: ${current_price:,.2f} → ${new_price:,.2f} (+3.0%)\n")
    
    for result in results:
        if result['position_id'] is None:
            result['pnl'] = 0.0
            result['final_balance'] = result['initial_balance']
            continue
        
        try:
            close_result = engine.close_position(
                result['position_id'],
                new_price
            )
            
            result['pnl'] = close_result['net_pnl']
            result['final_balance'] = close_result['final_balance']
            result['roi_pct'] = (result['final_balance'] / result['initial_balance'] - 1) * 100
            
            pnl_emoji = "🟢" if result['pnl'] > 0 else "🔴"
            print(f"{pnl_emoji} {result['name']}: PnL ${result['pnl']:+.2f} ({result['roi_pct']:+.1f}%)")
            
        except Exception as e:
            print(f"❌ {result['name']}: Close failed - {e}")
            result['pnl'] = 0.0
            result['final_balance'] = result['initial_balance']
    
    # Final Summary
    print("\n" + "="*70)
    print("📊 FINAL RESULTS")
    print("="*70)
    
    # Sortiere nach Performance
    results.sort(key=lambda x: x.get('pnl', 0), reverse=True)
    
    print(f"\n{'Rank':<6} {'Agent':<20} {'Initial':<12} {'Final':<12} {'PnL':<12} {'ROI'}")
    print("-" * 70)
    
    for i, result in enumerate(results, 1):
        pnl_str = f"${result.get('pnl', 0):+.2f}"
        roi_str = f"{result.get('roi_pct', 0):+.1f}%" if 'roi_pct' in result else "-"
        
        print(f"{i:<6} {result['name']:<20} ${result['initial_balance']:<11.2f} "
              f"${result['final_balance']:<11.2f} {pnl_str:<12} {roi_str}")
    
    print("-" * 70)
    
    total_pnl = sum(r.get('pnl', 0) for r in results)
    total_initial = sum(r['initial_balance'] for r in results)
    total_final = sum(r['final_balance'] for r in results)
    
    print(f"{'TOTAL':<6} {'':<20} ${total_initial:<11.2f} ${total_final:<11.2f} "
          f"${total_pnl:+.2f}")
    
    print("\n" + "="*70)
    print("✅ End-to-End Test abgeschlossen!")
    print("="*70 + "\n")


def _mock_decision(personality, balance):
    """Generiert Mock-Entscheidung basierend auf Persönlichkeit"""
    import random
    
    # Conservative Agents bleiben eher neutral
    if personality.risk_profile == 'conservative' and random.random() < 0.3:
        return {
            'action': 'neutral',
            'leverage': 1,
            'size_pct': 0,
            'size_usd': 0,
            'reasoning': 'Kein Setup erkannt - bleibe neutral'
        }
    
    # Random long/short
    action = random.choice(['long', 'short'])
    leverage = personality.preferred_leverage
    size_pct = personality.max_position_size_pct * 100 * random.uniform(0.7, 1.0)
    
    return {
        'action': action,
        'leverage': leverage,
        'size_pct': size_pct,
        'size_usd': (size_pct / 100) * balance,
        'reasoning': f'Mock-Entscheidung: {action} mit {leverage}x Hebel'
    }


if __name__ == "__main__":
    run_trading_simulation()
