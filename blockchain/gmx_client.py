"""
Mock GMX Trading Engine
Simuliert Perpetual Futures Trading ohne echte DEX-Interaktion
"""

import time
from typing import Dict, Optional, List
from enum import Enum
from dataclasses import dataclass
from datetime import datetime


class PositionSide(Enum):
    LONG = "long"
    SHORT = "short"


@dataclass
class Position:
    """Repräsentiert eine offene Trading Position"""
    position_id: str
    agent_id: str
    side: PositionSide
    entry_price: float
    size_usd: float
    leverage: int
    timestamp: float
    is_open: bool = True
    exit_price: Optional[float] = None
    pnl: Optional[float] = None


class MockGMXEngine:
    """Simuliert GMX v2 Perpetual Trading"""
    
    def __init__(self, trading_fee: float = 0.001, slippage: float = 0.005):
        """
        Args:
            trading_fee: Trading Fee in % (0.001 = 0.1%)
            slippage: Simulated Slippage (0.005 = 0.5%)
        """
        self.positions: Dict[str, Position] = {}
        self.position_counter = 0
        self.trading_fee = trading_fee
        self.slippage = slippage
        
        # Agent Balances (in USDC)
        self.balances: Dict[str, float] = {}
        
    def set_balance(self, agent_id: str, balance: float):
        """Setzt initiale Balance für einen Agent"""
        self.balances[agent_id] = balance
        
    def get_balance(self, agent_id: str) -> float:
        """Gibt aktuelle Balance zurück"""
        return self.balances.get(agent_id, 0.0)
    
    def open_position(
        self,
        agent_id: str,
        side: str,
        leverage: int,
        size_usd: float,
        current_price: float
    ) -> Dict:
        """
        Öffnet eine Perpetual Position
        
        Args:
            agent_id: Agent ID
            side: 'long' oder 'short'
            leverage: Hebel (1-5x)
            size_usd: Position Size in USD
            current_price: Aktueller ETH Preis
            
        Returns:
            Position Dictionary mit Details
        """
        # Validierung
        if leverage < 1 or leverage > 5:
            raise ValueError("Leverage muss zwischen 1-5x sein")
            
        if side not in ['long', 'short']:
            raise ValueError("Side muss 'long' oder 'short' sein")
        
        # Prüfe Balance
        required_collateral = size_usd / leverage
        fee = size_usd * self.trading_fee
        total_required = required_collateral + fee
        
        balance = self.get_balance(agent_id)
        if balance < total_required:
            raise ValueError(
                f"Nicht genug Balance! Benötigt: ${total_required:.2f}, "
                f"Verfügbar: ${balance:.2f}"
            )
        
        # Simuliere Slippage beim Entry
        entry_price = current_price * (1 + self.slippage if side == 'long' else 1 - self.slippage)
        
        # Erstelle Position
        self.position_counter += 1
        position_id = f"pos_{self.position_counter}"
        
        position = Position(
            position_id=position_id,
            agent_id=agent_id,
            side=PositionSide.LONG if side == 'long' else PositionSide.SHORT,
            entry_price=entry_price,
            size_usd=size_usd,
            leverage=leverage,
            timestamp=time.time()
        )
        
        self.positions[position_id] = position
        
        # Reduziere Balance um Collateral + Fee
        self.balances[agent_id] -= total_required
        
        return {
            'position_id': position_id,
            'side': side,
            'entry_price': entry_price,
            'size_usd': size_usd,
            'leverage': leverage,
            'collateral': required_collateral,
            'fee': fee,
            'timestamp': datetime.fromtimestamp(position.timestamp).isoformat()
        }
    
    def close_position(
        self,
        position_id: str,
        current_price: float
    ) -> Dict:
        """
        Schließt eine Position und berechnet PnL
        
        Args:
            position_id: Position ID
            current_price: Aktueller ETH Preis
            
        Returns:
            Close Summary mit PnL
        """
        if position_id not in self.positions:
            raise ValueError(f"Position {position_id} nicht gefunden")
            
        position = self.positions[position_id]
        
        if not position.is_open:
            raise ValueError(f"Position {position_id} ist bereits geschlossen")
        
        # Simuliere Slippage beim Exit
        exit_price = current_price * (
            1 - self.slippage if position.side == PositionSide.LONG 
            else 1 + self.slippage
        )
        
        # Berechne PnL
        price_change_pct = (
            (exit_price - position.entry_price) / position.entry_price
            if position.side == PositionSide.LONG
            else (position.entry_price - exit_price) / position.entry_price
        )
        
        # PnL = Position Size * Price Change % * Leverage
        raw_pnl = position.size_usd * price_change_pct * position.leverage
        
        # Abzug Closing Fee
        closing_fee = position.size_usd * self.trading_fee
        net_pnl = raw_pnl - closing_fee
        
        # Update Position
        position.exit_price = exit_price
        position.pnl = net_pnl
        position.is_open = False
        
        # Rückzahlung: Collateral + PnL
        collateral = position.size_usd / position.leverage
        final_return = collateral + net_pnl
        
        # Update Balance (kann negativ werden wenn Liquidation)
        self.balances[position.agent_id] += max(0, final_return)
        
        return {
            'position_id': position_id,
            'entry_price': position.entry_price,
            'exit_price': exit_price,
            'price_change_pct': price_change_pct * 100,
            'raw_pnl': raw_pnl,
            'closing_fee': closing_fee,
            'net_pnl': net_pnl,
            'final_balance': self.balances[position.agent_id],
            'is_liquidated': final_return <= 0
        }
    
    def get_position(self, position_id: str) -> Optional[Dict]:
        """Gibt Position Details zurück"""
        if position_id not in self.positions:
            return None
            
        pos = self.positions[position_id]
        return {
            'position_id': pos.position_id,
            'agent_id': pos.agent_id,
            'side': pos.side.value,
            'entry_price': pos.entry_price,
            'size_usd': pos.size_usd,
            'leverage': pos.leverage,
            'is_open': pos.is_open,
            'exit_price': pos.exit_price,
            'pnl': pos.pnl
        }
    
    def get_agent_positions(self, agent_id: str, open_only: bool = True) -> List[Dict]:
        """Gibt alle Positionen eines Agenten zurück"""
        agent_positions = []
        
        for pos in self.positions.values():
            if pos.agent_id == agent_id:
                if open_only and not pos.is_open:
                    continue
                agent_positions.append(self.get_position(pos.position_id))
                
        return agent_positions
    
    def calculate_unrealized_pnl(
        self,
        position_id: str,
        current_price: float
    ) -> float:
        """Berechnet aktuellen unrealized PnL einer offenen Position"""
        pos = self.positions.get(position_id)
        
        if not pos or not pos.is_open:
            return 0.0
            
        price_change_pct = (
            (current_price - pos.entry_price) / pos.entry_price
            if pos.side == PositionSide.LONG
            else (pos.entry_price - current_price) / pos.entry_price
        )
        
        return pos.size_usd * price_change_pct * pos.leverage


# Beispiel Usage
if __name__ == "__main__":
    engine = MockGMXEngine()
    
    # Setup Agent
    agent_id = "agent_1"
    engine.set_balance(agent_id, 10.0)
    
    print(f"Starting Balance: ${engine.get_balance(agent_id):.2f}\n")
    
    # Open Long Position
    current_price = 3000.0
    position = engine.open_position(
        agent_id=agent_id,
        side='long',
        leverage=3,
        size_usd=6.0,
        current_price=current_price
    )
    
    print("✅ Position Opened:")
    print(f"   Side: {position['side']}")
    print(f"   Entry: ${position['entry_price']:.2f}")
    print(f"   Size: ${position['size_usd']}")
    print(f"   Leverage: {position['leverage']}x")
    print(f"   Remaining Balance: ${engine.get_balance(agent_id):.2f}\n")
    
    # Simuliere Preisbewegung (+5%)
    new_price = 3150.0
    close_result = engine.close_position(position['position_id'], new_price)
    
    print("📊 Position Closed:")
    print(f"   Exit Price: ${close_result['exit_price']:.2f}")
    print(f"   Price Change: {close_result['price_change_pct']:.2f}%")
    print(f"   Net PnL: ${close_result['net_pnl']:.2f}")
    print(f"   Final Balance: ${close_result['final_balance']:.2f}")
    print(f"   ROI: {(close_result['final_balance'] / 10.0 - 1) * 100:.1f}%")
