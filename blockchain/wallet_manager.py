"""
Wallet Manager für Degen December Trading Agents
Generiert und verwaltet 7 Test-Wallets mit verschlüsselten Private Keys
"""

import json
import os
from typing import Dict, List
from web3 import Web3
from cryptography.fernet import Fernet
from eth_account import Account
from dotenv import load_dotenv

load_dotenv()

class WalletManager:
    def __init__(self, encryption_key: str = None):
        """
        Initialisiert Wallet Manager mit Verschlüsselung
        
        Args:
            encryption_key: 32-Byte Hex Key für AES-256 Verschlüsselung
        """
        if encryption_key is None:
            encryption_key = os.getenv('WALLET_ENCRYPTION_KEY')
            
        if not encryption_key:
            raise ValueError("WALLET_ENCRYPTION_KEY muss in .env gesetzt sein")
            
        # Fernet braucht base64-encoded 32-byte key
        self.cipher = Fernet(encryption_key.encode())
        self.wallets_file = "wallets/encrypted_keys.json"
        
    def generate_wallets(self, count: int = 7) -> List[Dict]:
        """
        Generiert neue Wallets mit Private Keys
        
        Args:
            count: Anzahl der zu generierenden Wallets (Default: 7)
            
        Returns:
            Liste mit Wallet-Daten (address, encrypted_key, agent_id)
        """
        wallets = []
        
        for i in range(count):
            # Generiere neuen Account
            account = Account.create()
            
            # Verschlüssele Private Key
            encrypted_key = self.cipher.encrypt(
                account.key.hex().encode()
            ).decode()
            
            wallet_data = {
                'agent_id': f'agent_{i+1}',
                'address': account.address,
                'encrypted_private_key': encrypted_key,
                'balance': float(os.getenv('INITIAL_BALANCE', 10.0))
            }
            
            wallets.append(wallet_data)
            print(f"✅ Wallet {i+1}: {account.address}")
            
        return wallets
    
    def save_wallets(self, wallets: List[Dict]):
        """Speichert verschlüsselte Wallets in JSON"""
        os.makedirs(os.path.dirname(self.wallets_file), exist_ok=True)
        
        with open(self.wallets_file, 'w') as f:
            json.dump(wallets, f, indent=2)
            
        print(f"\n💾 Wallets gespeichert in: {self.wallets_file}")
    
    def load_wallets(self) -> List[Dict]:
        """Lädt Wallets aus JSON"""
        if not os.path.exists(self.wallets_file):
            raise FileNotFoundError(f"Keine Wallets gefunden in {self.wallets_file}")
            
        with open(self.wallets_file, 'r') as f:
            return json.load(f)
    
    def decrypt_private_key(self, encrypted_key: str) -> str:
        """
        Entschlüsselt einen Private Key
        
        Args:
            encrypted_key: Verschlüsselter Private Key
            
        Returns:
            Private Key als Hex String
        """
        decrypted = self.cipher.decrypt(encrypted_key.encode())
        return decrypted.decode()
    
    def get_wallet(self, agent_id: str) -> Dict:
        """
        Gibt Wallet-Daten für einen bestimmten Agent zurück
        
        Args:
            agent_id: ID des Agenten (z.B. 'agent_1')
            
        Returns:
            Wallet Dictionary mit address, balance etc.
        """
        wallets = self.load_wallets()
        
        for wallet in wallets:
            if wallet['agent_id'] == agent_id:
                return wallet
                
        raise ValueError(f"Wallet für {agent_id} nicht gefunden")
    
    @staticmethod
    def generate_encryption_key() -> str:
        """
        Generiert einen neuen Encryption Key für .env
        
        Returns:
            Base64 encoded Fernet Key
        """
        key = Fernet.generate_key()
        return key.decode()


def main():
    """Setup Script: Generiert 7 Test-Wallets"""
    
    # Prüfe ob Encryption Key existiert
    if not os.getenv('WALLET_ENCRYPTION_KEY'):
        print("⚠️  Kein WALLET_ENCRYPTION_KEY in .env gefunden!")
        print("\nGeneriere neuen Key...")
        new_key = WalletManager.generate_encryption_key()
        print(f"\nFüge diesen Key in deine .env ein:")
        print(f"WALLET_ENCRYPTION_KEY={new_key}")
        
        # Erstelle .env wenn nicht vorhanden
        if not os.path.exists('.env'):
            with open('.env', 'w') as f:
                f.write(f"WALLET_ENCRYPTION_KEY={new_key}\n")
                f.write("ANTHROPIC_API_KEY=your_key_here\n")
                f.write("INITIAL_BALANCE=10.0\n")
            print("\n✅ .env Datei erstellt!")
        
        return
    
    # Initialisiere Manager
    manager = WalletManager()
    
    # Generiere Wallets
    print("\n🔐 Generiere 7 Test-Wallets...\n")
    wallets = manager.generate_wallets(count=7)
    
    # Speichere verschlüsselt
    manager.save_wallets(wallets)
    
    # Zeige Zusammenfassung
    print("\n" + "="*60)
    print("📊 WALLET ÜBERSICHT")
    print("="*60)
    for w in wallets:
        print(f"{w['agent_id']}: {w['address'][:10]}...{w['address'][-8:]}")
    print("="*60)
    print(f"\n✅ Setup abgeschlossen! Alle Keys verschlüsselt gespeichert.")
    print(f"⚠️  WICHTIG: Teile niemals deine encrypted_keys.json!")


if __name__ == "__main__":
    main()
