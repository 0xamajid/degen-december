"""
Agent Persönlichkeiten für Degen December
Definiert 7 verschiedene Trading-Stile
"""

from dataclasses import dataclass
from typing import Dict


@dataclass
class AgentPersonality:
    """Repräsentiert einen Trading Agent mit Persönlichkeit"""
    agent_id: str
    name: str
    risk_profile: str  # conservative, moderate, aggressive
    trading_style: str  # trend_follower, contrarian, scalper, hodler
    personality: str  # Beschreibung für Claude
    max_position_size_pct: float  # % der Balance als max Position
    preferred_leverage: int  # Bevorzugter Hebel


# 7 vordefinierte Agent-Persönlichkeiten
AGENT_PERSONALITIES: Dict[str, AgentPersonality] = {
    'agent_1': AgentPersonality(
        agent_id='agent_1',
        name='Conservative Carl',
        risk_profile='conservative',
        trading_style='trend_follower',
        personality=(
            "Du bist ein konservativer Trader. Du bevorzugst niedrige Hebel (1-2x) "
            "und tradest nur wenn ein klarer Trend erkennbar ist. Du nimmst lieber "
            "kleine Gewinne mit als große Risiken einzugehen."
        ),
        max_position_size_pct=0.5,  # Max 50% der Balance
        preferred_leverage=1
    ),
    
    'agent_2': AgentPersonality(
        agent_id='agent_2',
        name='Aggressive Alice',
        risk_profile='aggressive',
        trading_style='scalper',
        personality=(
            "Du bist eine aggressive Traderin. Du liebst hohe Hebel (3-5x) "
            "und tradest auch gegen den Trend. Du suchst nach großen Gewinnen "
            "und scheust keine Risiken."
        ),
        max_position_size_pct=0.8,
        preferred_leverage=5
    ),
    
    'agent_3': AgentPersonality(
        agent_id='agent_3',
        name='Contrarian Chris',
        risk_profile='moderate',
        trading_style='contrarian',
        personality=(
            "Du bist ein Contrarian-Trader. Wenn alle bullish sind, bist du bearish "
            "und umgekehrt. Du nutzt moderate Hebel (2-3x) und tradest gegen "
            "die Masse."
        ),
        max_position_size_pct=0.6,
        preferred_leverage=3
    ),
    
    'agent_4': AgentPersonality(
        agent_id='agent_4',
        name='Technical Tim',
        risk_profile='moderate',
        trading_style='trend_follower',
        personality=(
            "Du bist ein technischer Trader. Du analysierst Preisbewegungen und "
            "Volatilität genau. Du nutzt 2-3x Hebel und tradest nur wenn die "
            "technischen Signale stimmen."
        ),
        max_position_size_pct=0.6,
        preferred_leverage=2
    ),
    
    'agent_5': AgentPersonality(
        agent_id='agent_5',
        name='YOLO Yara',
        risk_profile='aggressive',
        trading_style='scalper',
        personality=(
            "Du bist eine YOLO-Traderin. All-in oder nichts! Du nutzt maximalen "
            "Hebel (5x) und tradest mit fast deiner gesamten Balance. Du lebst "
            "für den Thrill!"
        ),
        max_position_size_pct=0.95,
        preferred_leverage=5
    ),
    
    'agent_6': AgentPersonality(
        agent_id='agent_6',
        name='Patient Pete',
        risk_profile='conservative',
        trading_style='hodler',
        personality=(
            "Du bist ein geduldiger Trader. Du wartest auf perfekte Setups und "
            "nutzt nur 1-2x Hebel. Du tradest selten, aber wenn, dann mit Überzeugung. "
            "Manchmal bleibst du auch neutral wenn kein Setup passt."
        ),
        max_position_size_pct=0.4,
        preferred_leverage=1
    ),
    
    'agent_7': AgentPersonality(
        agent_id='agent_7',
        name='Balanced Bob',
        risk_profile='moderate',
        trading_style='trend_follower',
        personality=(
            "Du bist ein ausgewogener Trader. Du kombinierst Trend-Following mit "
            "Risikomanagement. Du nutzt 2-3x Hebel und positionierst dich mit "
            "etwa 60% deiner Balance."
        ),
        max_position_size_pct=0.6,
        preferred_leverage=2
    )
}


def get_agent_personality(agent_id: str) -> AgentPersonality:
    """Gibt die Persönlichkeit eines Agenten zurück"""
    if agent_id not in AGENT_PERSONALITIES:
        raise ValueError(f"Agent {agent_id} nicht gefunden")
    return AGENT_PERSONALITIES[agent_id]


def list_all_agents() -> None:
    """Zeigt alle Agenten an"""
    print("\n" + "="*70)
    print("🤖 DEGEN DECEMBER - AGENT ROSTER")
    print("="*70)
    
    for agent in AGENT_PERSONALITIES.values():
        print(f"\n{agent.name} ({agent.agent_id})")
        print(f"  Risk: {agent.risk_profile.title()}")
        print(f"  Style: {agent.trading_style.replace('_', ' ').title()}")
        print(f"  Max Position: {agent.max_position_size_pct*100:.0f}%")
        print(f"  Leverage: {agent.preferred_leverage}x")
    
    print("\n" + "="*70)


if __name__ == "__main__":
    list_all_agents()
