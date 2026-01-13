"""
🌐 Module d'Acquisition de Données
----------------------------------
Gère la récupération des données historiques depuis différentes sources :
- Binance API (Cryptos)
- Yahoo Finance (Actions, Indices, Forex)
- Fichiers CSV locaux
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import yfinance as yf
import requests
import io


class DataFetcher:
    """Classe utilitaire pour l'extraction et la validation de données financières."""
    
    @staticmethod
    def fetch_binance_data(symbol, interval='1d', start_date=None, end_date=None):
        """
        Récupère les données Klines (OHLCV) directement via l'API publique de Binance.
        Gère la pagination automatique si l'intervalle temporel dépasse la limite de 1000 points.
        """
        try:
            base_url = "https://api.binance.com/api/v3/klines"
            
            # Conversion des dates en timestamps millisecondes (requis par Binance)
            if start_date:
                start_ts = int(datetime.strptime(start_date, '%Y-%m-%d').timestamp() * 1000)
            else:
                start_ts = int((datetime.now() - timedelta(days=365)).timestamp() * 1000)
            
            if end_date:
                end_ts = int(datetime.strptime(end_date, '%Y-%m-%d').timestamp() * 1000)
            else:
                end_ts = int(datetime.now().timestamp() * 1000)
            
            params = {
                'symbol': symbol,
                'interval': interval,
                'startTime': start_ts,
                'endTime': end_ts,
                'limit': 1000
            }
            
            all_data = []
            current_start = start_ts
            
            # Boucle de pagination pour récupérer l'historique complet
            while current_start < end_ts:
                params['startTime'] = current_start
                response = requests.get(base_url, params=params, timeout=10)
                response.raise_for_status()
                
                data = response.json()
                if not data:
                    break
                
                all_data.extend(data)
                current_start = data[-1][0] + 1
            
            # Structuration du DataFrame
            df = pd.DataFrame(all_data, columns=[
                'timestamp', 'open', 'high', 'low', 'close', 'volume',
                'close_time', 'quote_asset_volume', 'number_of_trades',
                'taker_buy_base', 'taker_buy_quote', 'ignore'
            ])
            
            # Nettoyage et conversion des types
            df['timestamp'] = pd.to_datetime(df['timestamp'], unit='ms')
            for col in ['open', 'high', 'low', 'close', 'volume']:
                df[col] = df[col].astype(float)
            
            df = df[['timestamp', 'open', 'high', 'low', 'close', 'volume']]
            df.set_index('timestamp', inplace=True)
            
            return df
            
        except Exception as e:
            raise Exception(f"Erreur API Binance : {str(e)}")
    
    @staticmethod
    def fetch_yahoo_finance_data(symbol, start_date=None, end_date=None):
        """
        Récupère les données via la bibliothèque yfinance.
        Idéal pour les actions (AAPL, TSLA) et les indices (^GSPC).
        """
        try:
            if not start_date:
                start_date = (datetime.now() - timedelta(days=365)).strftime('%Y-%m-%d')
            if not end_date:
                end_date = datetime.now().strftime('%Y-%m-%d')
            
            # Téléchargement sans barre de progression pour un log propre
            df = yf.download(symbol, start=start_date, end=end_date, progress=False)
            
            # Normalisation des colonnes en minuscules pour la cohérence du projet
            # yfinance peut retourner un MultiIndex (tuple) pour les colonnes
            if isinstance(df.columns, pd.MultiIndex):
                df.columns = [col[0].lower() for col in df.columns]
            else:
                df.columns = [col.lower() for col in df.columns]
            
            return df
            
        except Exception as e:
            raise Exception(f"Erreur Yahoo Finance : {str(e)}")
    
    @staticmethod
    def load_csv_data(file_path, date_column='Date', price_column='Close'):
        """
        Charge un fichier CSV local ou uploadé via Streamlit.
        Tente de normaliser les colonnes de prix si elles ne sont pas nommées 'close'.
        """
        try:
            # Gère les chemins de fichiers ou les objets fichiers Streamlit
            df = pd.read_csv(file_path)
            
            # Conversion de la date en index temporel
            if date_column in df.columns:
                df[date_column] = pd.to_datetime(df[date_column])
                df.set_index(date_column, inplace=True)
            
            df.columns = [col.lower() for col in df.columns]
            
            # Mapping flexible du prix de clôture
            if 'close' not in df.columns:
                if price_column.lower() in df.columns:
                    df['close'] = df[price_column.lower()]
                else:
                    raise ValueError(f"La colonne de prix '{price_column}' est manquante.")
            
            return df
            
        except Exception as e:
            raise Exception(f"Erreur de lecture CSV : {str(e)}")
    
    @staticmethod
    def validate_data(df):
        """
        Vérifie l'intégrité des données avant analyse.
        - Vérifie la présence des colonnes minimales.
        - Détecte les valeurs manquantes (NaN).
        - Détecte les prix aberrants (<= 0).
        """
        if df.empty:
            return False, "Le jeu de données est vide."
        
        required_columns = ['close']
        missing_columns = [col for col in required_columns if col not in df.columns]
        
        if missing_columns:
            return False, f"Colonnes obligatoires manquantes : {', '.join(missing_columns)}"
        
        if df['close'].isnull().any():
            return False, "Valeurs manquantes (NaN) détectées dans le prix de clôture."
        
        if (df['close'] <= 0).any():
            return False, "Prix négatifs ou nuls détectés (données corrompues)."
        
        return True, "Données conformes."