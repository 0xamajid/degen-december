"""
Price Feed für Krypto-Preisdaten
Nutzt CoinGecko API (kostenlos, kein API Key nötig)
"""

import requests
from typing import Dict, List, Optional
from datetime import datetime, timedelta
import time


class PriceFeed:
    """Holt Preisdaten von CoinGecko"""
    
    def __init__(self, use_demo_mode: bool = False):
        """
        Args:
            use_demo_mode: Falls True, nutze Demo-Daten statt API
        """
        self.base_url = "https://api.coingecko.com/api/v3"
        self.use_demo_mode = use_demo_mode
        self.cache = {}
        self.cache_duration = 60  # Sekunden
        
    def get_eth_price(self) -> float:
        """
        Holt aktuellen ETH Preis in USD
        
        Returns:
            ETH Preis in USD
        """
        if self.use_demo_mode:
            # Demo: Simuliere Preis mit leichter Variation
            import random
            base = 3000.0
            variation = random.uniform(-50, 50)
            return base + variation
        
        # Prüfe Cache
        cache_key = 'eth_price'
        if cache_key in self.cache:
            cached_time, cached_value = self.cache[cache_key]
            if time.time() - cached_time < self.cache_duration:
                return cached_value
        
        try:
            url = f"{self.base_url}/simple/price"
            params = {
                'ids': 'ethereum',
                'vs_currencies': 'usd'
            }
            
            response = requests.get(url, params=params, timeout=10)
            response.raise_for_status()
            
            data = response.json()
            price = data['ethereum']['usd']
            
            # Cache speichern
            self.cache[cache_key] = (time.time(), price)
            
            return float(price)
            
        except Exception as e:
            print(f"⚠️  Fehler beim Abrufen des ETH Preises: {e}")
            # Fallback auf cached value wenn vorhanden
            if cache_key in self.cache:
                return self.cache[cache_key][1]
            raise
    
    def get_eth_trend(self, days: int = 7) -> Dict:
        """
        Holt historische ETH Preise für Trend-Analyse
        
        Args:
            days: Anzahl Tage rückwirkend (1-90)
            
        Returns:
            Dictionary mit Trend-Informationen
        """
        if self.use_demo_mode:
            # Demo: Generiere fake Trend
            import random
            current = 3000.0
            change_7d = random.uniform(-15, 15)
            return {
                'current_price': current,
                'price_7d_ago': current * (1 - change_7d/100),
                'change_7d_pct': change_7d,
                'trend': 'bullish' if change_7d > 0 else 'bearish',
                'volatility': abs(change_7d)
            }
        
        cache_key = f'eth_trend_{days}d'
        if cache_key in self.cache:
            cached_time, cached_value = self.cache[cache_key]
            if time.time() - cached_time < self.cache_duration:
                return cached_value
        
        try:
            url = f"{self.base_url}/coins/ethereum/market_chart"
            params = {
                'vs_currency': 'usd',
                'days': days,
                'interval': 'daily'
            }
            
            response = requests.get(url, params=params, timeout=10)
            response.raise_for_status()
            
            data = response.json()
            prices = data['prices']  # [[timestamp, price], ...]
            
            if not prices or len(prices) < 2:
                raise ValueError("Nicht genug Preisdaten erhalten")
            
            # Aktuelle und alte Preise
            current_price = prices[-1][1]
            old_price = prices[0][1]
            
            # Berechne Änderung
            change_pct = ((current_price - old_price) / old_price) * 100
            
            # Berechne Volatilität (Std. Abweichung)
            price_values = [p[1] for p in prices]
            avg = sum(price_values) / len(price_values)
            variance = sum((p - avg) ** 2 for p in price_values) / len(price_values)
            volatility = (variance ** 0.5) / avg * 100
            
            result = {
                'current_price': current_price,
                'price_7d_ago': old_price,
                'change_7d_pct': change_pct,
                'trend': 'bullish' if change_pct > 0 else 'bearish',
                'volatility': volatility,
                'data_points': len(prices)
            }
            
            # Cache
            self.cache[cache_key] = (time.time(), result)
            
            return result
            
        except Exception as e:
            print(f"⚠️  Fehler beim Abrufen der Trend-Daten: {e}")
            if cache_key in self.cache:
                return self.cache[cache_key][1]
            raise
    
    def get_market_summary(self) -> Dict:
        """
        Kombiniert Preis und Trend für Agent-Entscheidungen
        
        Returns:
            Market Summary Dictionary
        """
        price = self.get_eth_price()
        trend = self.get_eth_trend(days=7)
        
        return {
            'timestamp': datetime.now().isoformat(),
            'eth_price_usd': price,
            'trend_7d': trend['trend'],
            'change_7d_pct': trend['change_7d_pct'],
            'volatility': trend['volatility']
        }


# Test
if __name__ == "__main__":
    # Test mit Demo Mode
    feed = PriceFeed(use_demo_mode=True)
    
    print("🔍 Teste Price Feed...\n")
    
    # ETH Preis
    price = feed.get_eth_price()
    print(f"ETH Price: ${price:,.2f}")
    
    # Trend
    trend = feed.get_eth_trend(days=7)
    print(f"\n7-Tage Trend:")
    print(f"  Change: {trend['change_7d_pct']:+.2f}%")
    print(f"  Trend: {trend['trend']}")
    print(f"  Volatility: {trend['volatility']:.2f}%")
    
    # Market Summary
    summary = feed.get_market_summary()
    print(f"\n📊 Market Summary:")
    print(f"  Price: ${summary['eth_price_usd']:,.2f}")
    print(f"  7d Change: {summary['change_7d_pct']:+.2f}%")
    print(f"  Trend: {summary['trend_7d']}")
