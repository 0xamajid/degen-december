"""
Decision Engine - Nutzt Claude Agent SDK für Trading-Entscheidungen
Verwendet Anthropic's Agent Framework mit Tool-Use
"""

import os
from anthropic import Anthropic
from typing import Dict, Optional
from agents.personalities import get_agent_personality
from dotenv import load_dotenv

load_dotenv()


class TradingDecisionEngine:
    """Claude Agent SDK powered Trading Decision Maker"""
    
    def __init__(self):
        api_key = os.getenv('ANTHROPIC_API_KEY')
        if not api_key:
            raise ValueError("ANTHROPIC_API_KEY fehlt in .env")
        
        self.client = Anthropic(api_key=api_key)
        self.model = "claude-sonnet-4-20250514"
        
        # Agent SDK: Definiere Trading Decision Tool
        self.tools = [{
            "name": "make_trade_decision",
            "description": "Analyze market data and make a trading decision based on agent personality",
            "input_schema": {
                "type": "object",
                "properties": {
                    "action": {
                        "type": "string",
                        "enum": ["long", "short", "neutral"],
                        "description": "Trading direction"
                    },
                    "leverage": {
                        "type": "integer",
                        "minimum": 1,
                        "maximum": 5,
                        "description": "Position leverage"
                    },
                    "size_pct": {
                        "type": "number",
                        "minimum": 0,
                        "maximum": 100,
                        "description": "Position size as % of balance"
                    },
                    "reasoning": {
                        "type": "string",
                        "description": "1-2 sentence explanation for the decision"
                    }
                },
                "required": ["action", "reasoning"]
            }
        }]
        
    def make_trade_decision(
        self,
        agent_id: str,
        market_data: Dict,
        current_balance: float
    ) -> Dict:
        """
        Lässt Claude Agent eine Trading-Entscheidung treffen
        Nutzt Tool-Use Loop für strukturierte Outputs
        
        Args:
            agent_id: Agent ID
            market_data: Market Summary von Price Feed
            current_balance: Aktuelle Balance des Agents
            
        Returns:
            Trading Decision Dictionary
        """
        personality = get_agent_personality(agent_id)
        prompt = self._build_prompt(personality, market_data, current_balance)
        
        try:
            # Agent SDK: Agentic Loop mit Tool-Use
            messages = [{"role": "user", "content": prompt}]
            
            # Loop für Tool-Calls
            while True:
                response = self.client.messages.create(
                    model=self.model,
                    max_tokens=2048,
                    tools=self.tools,
                    messages=messages
                )
                
                # Check if tool was used
                if response.stop_reason == "tool_use":
                    tool_use = next(
                        (block for block in response.content if block.type == "tool_use"),
                        None
                    )
                    
                    if tool_use and tool_use.name == "make_trade_decision":
                        # Parse Tool Input
                        decision = tool_use.input
                        
                        # Validate & Apply Constraints
                        return self._validate_decision(decision, personality, current_balance)
                
                # Fallback: Parse text response
                elif response.stop_reason == "end_turn":
                    text = next(
                        (block.text for block in response.content if hasattr(block, "text")),
                        ""
                    )
                    return self._parse_decision(text, personality, current_balance)
                
                break  # Prevent infinite loop
            
            # Fallback: Neutral
            return {
                'action': 'neutral',
                'reasoning': 'No decision made by agent'
            }
            
        except Exception as e:
            print(f"⚠️  Claude Agent Error: {e}")
            return {
                'action': 'neutral',
                'reasoning': f'API Error: {str(e)}'
            }
    
    def _validate_decision(
        self,
        decision: Dict,
        personality: 'AgentPersonality',
        balance: float
    ) -> Dict:
        """Validiert und normalisiert Tool-Output"""
        
        action = decision.get('action', 'neutral').lower()
        leverage = decision.get('leverage', 1)
        size_pct = decision.get('size_pct', 0)
        reasoning = decision.get('reasoning', 'No reasoning provided')
        
        # Enforce constraints
        leverage = max(1, min(5, int(leverage)))
        max_pct = personality.max_position_size_pct * 100
        size_pct = max(0, min(max_pct, float(size_pct)))
        
        # Berechne USD Size
        size_usd = (size_pct / 100) * balance if action != 'neutral' else 0.0
        
        return {
            'action': action,
            'leverage': leverage,
            'size_pct': size_pct,
            'size_usd': size_usd,
            'reasoning': reasoning
        }
    
    def _build_prompt(
        self,
        personality: 'AgentPersonality',
        market_data: Dict,
        balance: float
    ) -> str:
        """Erstellt den Prompt für Claude Agent SDK"""
        
        return f"""Du bist {personality.name}, ein Trading Agent.

**Persönlichkeit:**
{personality.personality}

**Trading-Profile:**
- Risk: {personality.risk_profile}
- Style: {personality.trading_style}
- Max Position: {personality.max_position_size_pct*100:.0f}% der Balance
- Preferred Leverage: {personality.preferred_leverage}x

**Aktuelle Balance:** ${balance:.2f} USDC

**Market Data:**
- ETH Preis: ${market_data['eth_price_usd']:,.2f}
- 7d Trend: {market_data['trend_7d']} ({market_data['change_7d_pct']:+.2f}%)
- Volatilität: {market_data['volatility']:.2f}%

**Aufgabe:**
Analysiere die Market-Daten und triff eine Trading-Entscheidung gemäß deiner Persönlichkeit.

Nutze das Tool `make_trade_decision` um deine Entscheidung zu kommunizieren.

Wichtig:
- Bei 'neutral' setze leverage=1, size_pct=0
- SIZE_PCT max {personality.max_position_size_pct*100:.0f}% (dein Limit)
- Bleib deiner Persönlichkeit treu!"""
    
    def _parse_decision(
        self,
        response: str,
        personality: 'AgentPersonality',
        balance: float
    ) -> Dict:
        """Parsed Claude's Antwort"""
        
        lines = response.strip().split('\n')
        decision = {
            'action': 'neutral',
            'leverage': 1,
            'size_pct': 0,
            'size_usd': 0.0,
            'reasoning': 'No reasoning provided'
        }
        
        for line in lines:
            line = line.strip()
            
            if line.startswith('ACTION:'):
                action = line.split(':', 1)[1].strip().lower()
                if action in ['long', 'short', 'neutral']:
                    decision['action'] = action
                    
            elif line.startswith('LEVERAGE:'):
                try:
                    leverage = int(line.split(':', 1)[1].strip())
                    decision['leverage'] = max(1, min(5, leverage))
                except:
                    pass
                    
            elif line.startswith('SIZE_PCT:'):
                try:
                    size_pct = float(line.split(':', 1)[1].strip())
                    # Enforce max position size
                    max_pct = personality.max_position_size_pct * 100
                    decision['size_pct'] = max(0, min(max_pct, size_pct))
                except:
                    pass
                    
            elif line.startswith('REASONING:'):
                decision['reasoning'] = line.split(':', 1)[1].strip()
        
        # Berechne USD Size
        if decision['action'] != 'neutral':
            decision['size_usd'] = (decision['size_pct'] / 100) * balance
        
        return decision


# Test
if __name__ == "__main__":
    # Demo ohne echten API Call
    print("⚠️  Für echten Test: ANTHROPIC_API_KEY in .env setzen\n")
    
    # Mock Decision
    mock_decision = {
        'action': 'long',
        'leverage': 3,
        'size_pct': 60,
        'size_usd': 6.0,
        'reasoning': 'Bullish trend mit moderater Volatilität'
    }
    
    print("📊 Mock Trading Decision:")
    print(f"  Action: {mock_decision['action'].upper()}")
    print(f"  Leverage: {mock_decision['leverage']}x")
    print(f"  Size: ${mock_decision['size_usd']:.2f} ({mock_decision['size_pct']:.0f}%)")
    print(f"  Reasoning: {mock_decision['reasoning']}")
