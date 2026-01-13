"""
📊 Module de Calculs Financiers
-------------------------------
Ce module centralise tous les calculs mathématiques et indicateurs techniques.
Il utilise le décorateur `@st.cache_data` pour éviter les calculs redondants
et optimiser la réactivité de l'interface.
"""

import streamlit as st
import pandas as pd
import numpy as np

class FinancialCalculations:
    """Classe utilitaire pour les calculs d'indicateurs et statistiques."""

    @st.cache_data
    @staticmethod
    def calculate_sma(series, period=20):
        """
        Moyenne Mobile Simple (SMA).
        Formule : (1/n) * Σ(Prix_i) sur les n dernières périodes.
        """
        return series.rolling(window=period).mean()

    @st.cache_data
    @staticmethod
    def calculate_ema(series, period=20):
        """
        Moyenne Mobile Exponentielle (EMA).
        Plus réactive qu'une SMA car elle donne plus de poids aux prix récents.
        """
        return series.ewm(span=period, adjust=False).mean()

    @st.cache_data
    @staticmethod
    def calculate_rsi(series, period=14):
        """
        Relative Strength Index (RSI).
        Utilise la méthode de Wilder (EMA avec alpha = 1/n).
        - Surachat : > 70
        - Survente : < 30
        """
        delta = series.diff()
        gain = delta.where(delta > 0, 0)
        loss = -delta.where(delta < 0, 0)
        
        # Moyenne d'Wilder (Welles Wilder's Smoothing)
        # alpha = 1/period est la norme pour le RSI
        avg_gain = gain.ewm(alpha=1/period, min_periods=period, adjust=False).mean()
        avg_loss = loss.ewm(alpha=1/period, min_periods=period, adjust=False).mean()
        
        rs = avg_gain / avg_loss
        
        # Protection contre la division par zéro (marché à plat)
        rsi = 100 - (100 / (1 + rs))
        return rsi.fillna(50)  # On retourne 50 par défaut si pas de mouvement

    @st.cache_data
    @staticmethod
    def calculate_macd(series, fast=12, slow=26, signal=9):
        """
        MACD (Moving Average Convergence Divergence).
        Indicateur de tendance montrant la relation entre deux moyennes mobiles.
        Retourne un DataFrame avec la ligne MACD, le Signal et l'Histogramme.
        """
        ema_fast = series.ewm(span=fast, adjust=False).mean()
        ema_slow = series.ewm(span=slow, adjust=False).mean()
        macd_line = ema_fast - ema_slow
        signal_line = macd_line.ewm(span=signal, adjust=False).mean()
        histogram = macd_line - signal_line
        return pd.DataFrame({
            'macd': macd_line,
            'signal': signal_line,
            'histogram': histogram
        })

    @st.cache_data
    @staticmethod
    def calculate_bollinger_bands(series, period=20, std_dev=2):
        """
        Bandes de Bollinger.
        Composées d'une SMA (milieu) et de deux bandes (haut/bas) basées sur l'écart-type.
        Identifie la volatilité du marché.
        """
        sma = series.rolling(window=period).mean()
        std = series.rolling(window=period).std()
        upper_band = sma + (std * std_dev)
        lower_band = sma - (std * std_dev)
        return pd.DataFrame({
            'upper': upper_band,
            'middle': sma,
            'lower': lower_band
        })

    @st.cache_data
    @staticmethod
    def calculate_log_returns(prices):
        """Calcul des rendements logarithmiques : ln(P_t / P_{t-1})."""
        return np.log(prices[1:] / prices[:-1])

    @st.cache_data
    @staticmethod
    def calculate_volatility_annual(returns, periods=252):
        """Volatilité annualisée basée sur l'écart-type d'échantillon (ddof=1)."""
        return np.std(returns, ddof=1) * np.sqrt(periods)

class BacktestingEngine:
    """Moteur de simulation de stratégies de trading (Backtesting)."""
    
    @staticmethod
    def run_sma_crossover(df, short_window=20, long_window=50):
        """
        Stratégie de Croisement de Moyennes Mobiles (Golden/Death Cross).
        - Achat : Quand SMA courte passe au-dessus de SMA longue.
        - Vente : Quand SMA courte repasse en-dessous.
        """
        signals = pd.DataFrame(index=df.index)
        signals['price'] = df['close']
        signals['short_mavg'] = df['close'].rolling(window=short_window).mean()
        signals['long_mavg'] = df['close'].rolling(window=long_window).mean()
        signals['signal'] = 0.0
        # Génération du signal
        signals['signal'][short_window:] = np.where(
            signals['short_mavg'][short_window:] > signals['long_mavg'][short_window:], 1.0, 0.0
        )
        # Identification des changements de position
        signals['positions'] = signals['signal'].diff()
        return signals
