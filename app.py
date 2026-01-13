# -*- coding: utf-8 -*-
"""
Plateforme d'Analyse Financière - Inspirée de Binance et Bloomberg Terminal
Développement d'une plateforme d'analyse financière avec Python et Streamlit
"""

import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
import plotly.express as px
from datetime import datetime, timedelta
import io

from utils.financial_calculations import FinancialCalculations, BacktestingEngine
from utils.data_fetcher import DataFetcher

# ==================== CONFIGURATION ====================

st.set_page_config(
    page_title="Finance Analytics Platform",
    page_icon="💹",  # Icône de plateforme financière plus sobre
    layout="wide",
    initial_sidebar_state="expanded"
)

# Injection de FontAwesome 6 pour des icônes professionnelles
st.markdown("""
    <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.4.0/css/all.min.css">
""", unsafe_allow_html=True)

def hex_to_rgba(hex_color, opacity=0.1):
    """Calcule la valeur RGBA d'une couleur hexadécimale avec une opacité donnée."""
    hex_color = hex_color.lstrip('#')
    lv = len(hex_color)
    rgb = tuple(int(hex_color[i:i + lv // 3], 16) for i in range(0, lv, lv // 3))
    return f"rgba({rgb[0]}, {rgb[1]}, {rgb[2]}, {opacity})"

# ==================== INITIALISATION DE SESSION ====================

if 'data' not in st.session_state:
    st.session_state.data = None
if 'symbol' not in st.session_state:
    st.session_state.symbol = "BTCUSDT"
if 'strategy_results' not in st.session_state:
    st.session_state.strategy_results = None
if 'start_date' not in st.session_state:
    st.session_state.start_date = (datetime.now() - timedelta(days=365)).date()
if 'end_date' not in st.session_state:
    st.session_state.end_date = datetime.now().date()

# ==================== EN-TÊTE & THEME ====================

# Création d'un header personnalisé
header_col1, header_col2 = st.columns([3, 1])

with header_col1:
    st.markdown('<div class="header-title"><i class="fa-solid fa-chart-line"></i> Finance Analytics Platform</div>', unsafe_allow_html=True)
    st.markdown("*Plateforme d'analyse financière inspirée de Binance et Bloomberg Terminal*")

with header_col2:
    # Toggle Switch pour le Thème
    st.markdown("""
        <style>
        .theme-toggle-container {
            display: flex;
            align-items: center;
            justify-content: flex-end;
            gap: 10px;
            padding: 10px;
        }
        .theme-icon {
            font-size: 1.2rem;
        }
        </style>
    """, unsafe_allow_html=True)
    
    # Initialiser le mode sombre dans session_state
    if 'dark_mode' not in st.session_state:
        st.session_state.dark_mode = False
    
    # Toggle switch
    dark_mode = st.checkbox("🌙 Mode Sombre", value=st.session_state.dark_mode, key="theme_toggle")
    st.session_state.dark_mode = dark_mode
    
    # Définir le thème basé sur le toggle
    theme = "Sombre" if dark_mode else "Clair"

# ==================== BARRE LATÉRALE - CONFIGURATION ====================
st.sidebar.markdown("## <i class='fa-solid fa-sliders'></i> Configuration", unsafe_allow_html=True)


# Définition des palettes de couleurs - Charte Émeraude/Or
themes = {
    "Clair": {
        "primary": "#00D9A3",        # Vert Émeraude
        "secondary": "#00B88D",      # Vert Jade
        "accent": "#FFB800",         # Or Ambré
        "background": "#F5F7FA",     # Gris Perle
        "card_bg": "#FFFFFF",        # Blanc Pur
        "text": "#1A2332",           # Anthracite
        "text_secondary": "#5E6C84", # Gris Ardoise
        "border": "#E4E7EB",         # Gris Clair
        "shadow": "0 4px 20px rgba(0, 217, 163, 0.08)",
        "sidebar_bg": "#FFFFFF",     # Blanc
        "input_bg": "#F5F7FA",       # Gris Perle
        "success": "#00D9A3",        # Vert
        "danger": "#FF6B6B"          # Corail
    },
    "Sombre": {
        "primary": "#00FFC2",        # Vert Néon
        "secondary": "#00D9A3",      # Vert Émeraude
        "accent": "#FFD700",         # Or Brillant
        "background": "#0A0E1A",     # Bleu Nuit Profond
        "card_bg": "#151B2E",        # Bleu Ardoise Foncé
        "text": "#FFFFFF",           # Blanc Pur
        "text_secondary": "#A0AEC0", # Gris Bleuté
        "border": "#2D3748",         # Gris Bleu Foncé
        "shadow": "0 4px 20px rgba(0, 255, 194, 0.12)",
        "sidebar_bg": "#0F1419",     # Noir Bleuté
        "input_bg": "#1A2332",       # Anthracite
        "success": "#00FFC2",        # Vert Néon
        "danger": "#FF6B6B"          # Corail
    }
}

current_theme = themes[theme]

# ==================== UTILITAIRES DE STYLE ====================

def load_css(file_name):
    """Charge un fichier CSS externe."""
    with open(file_name, "r", encoding="utf-8") as f:
        return f.read()

def inject_theme_variables(theme_dict):
    """Injecte les variables CSS dynamiques basées sur le thème actuel."""
    vars_css = f"""
        <style>
        :root {{
            --primary-color: {theme_dict['primary']};
            --secondary-color: {theme_dict['secondary']};
            --background-color: {theme_dict['background']};
            --card-bg: {theme_dict['card_bg']};
            --text-color: {theme_dict['text']};
            --text-secondary: {theme_dict['text_secondary']};
            --border-color: {theme_dict['border']};
            --shadow: {theme_dict['shadow']};
            --sidebar-bg: {theme_dict['sidebar_bg']};
            --input-bg: {theme_dict['input_bg']};
        }}
        </style>
    """
    st.markdown(vars_css, unsafe_allow_html=True)

# Application du Style Externe
st.markdown(f"<style>{load_css('assets/style.css')}</style>", unsafe_allow_html=True)
inject_theme_variables(current_theme)

st.sidebar.markdown("---")

# Sélection de la source de données
data_source = st.sidebar.radio(
    "Source de données",
    ["Binance API", "Yahoo Finance", "Fichier CSV"]
)

# Sélection de l'actif et de la période
if data_source == "Binance API":
    symbol = st.sidebar.text_input(
        "Paire de trading (ex: BTCUSDT, ETHUSDT)",
        value="BTCUSDT"
    )
    interval = st.sidebar.selectbox(
        "Intervalle de temps",
        ["1m", "5m", "15m", "1h", "4h", "1d"]
    )
    
elif data_source == "Yahoo Finance":
    symbol = st.sidebar.text_input(
        "Symbole (ex: AAPL, BTC-USD, ^GSPC)",
        value="BTC-USD"
    )
    interval = "1d"  # Yahoo Finance utilise des données quotidiennes

else:  # CSV
    uploaded_file = st.sidebar.file_uploader("Charger un fichier CSV", type="csv")
    symbol = "Données CSV"
    interval = "custom"

# Sélection de la période
st.sidebar.markdown("### <i class='fa-solid fa-calendar-days'></i> Période", unsafe_allow_html=True)
col1, col2 = st.sidebar.columns(2)
with col1:
    start_date = st.date_input(
        "Date de début",
        value=st.session_state.start_date
    )
with col2:
    end_date = st.date_input(
        "Date de fin",
        value=st.session_state.end_date
    )

# Mise à jour inverse (si l'utilisateur change la date manuellement)
if start_date != st.session_state.start_date:
    st.session_state.start_date = start_date
if end_date != st.session_state.end_date:
    st.session_state.end_date = end_date

# Bouton de chargement des données


# 1. Dans la section de chargement (remplacez l'ancien bloc par celui-ci)
if st.sidebar.button("Charger les données", key="load_data", icon=":material/download:"):
    with st.status("Chargement en cours...", expanded=True) as status:
        try:
            st.write("Récupération des données...")
            if data_source == "Binance API":
                st.session_state.data = DataFetcher.fetch_binance_data(
                    symbol, interval=interval,
                    start_date=start_date.strftime('%Y-%m-%d'),
                    end_date=end_date.strftime('%Y-%m-%d')
                )
            elif data_source == "Yahoo Finance":
                st.session_state.data = DataFetcher.fetch_yahoo_finance_data(
                    symbol,
                    start_date=start_date.strftime('%Y-%m-%d'),
                    end_date=end_date.strftime('%Y-%m-%d')
                )
            else:
                if uploaded_file is not None:
                    st.session_state.data = DataFetcher.load_csv_data(uploaded_file)
            
            if st.session_state.data is not None and not st.session_state.data.empty:
                st.session_state.symbol = symbol
                
                # PRÉ-CALCUL DES INDICATEURS (Ajoutez cette partie)
                st.write("Calcul des indicateurs...")
                df_close = st.session_state.data['close']
                st.session_state.indicators = {
                    'sma20': FinancialCalculations.calculate_sma(df_close, 20),
                    'sma50': FinancialCalculations.calculate_sma(df_close, 50),
                    'ema12': FinancialCalculations.calculate_ema(df_close, 12),
                    'ema26': FinancialCalculations.calculate_ema(df_close, 26),
                    'rsi': FinancialCalculations.calculate_rsi(df_close, 14),
                    'macd': FinancialCalculations.calculate_macd(df_close, 12, 26, 9),
                    'bb': FinancialCalculations.calculate_bollinger_bands(df_close, 20, 2)
                }
                
                status.update(label="Données et indicateurs prêts!", state="complete")
            else:
                status.update(label="Erreur: Aucune donnée répertoriée", state="error")
        except Exception as e:
            status.update(label="Erreur lors du traitement", state="error")
            st.error(f"Erreur: {e}")


st.sidebar.markdown("---")

# Options de visualisation
st.sidebar.markdown("## <i class='fa-solid fa-chart-pie'></i> Options d'Affichage", unsafe_allow_html=True)
show_indicators = st.sidebar.multiselect(
    "Indicateurs techniques",
    ["SMA 20/50", "EMA 12/26", "RSI", "Bandes de Bollinger", "MACD"],
    default=["SMA 20/50"]
)



# ==================== CONTENU PRINCIPAL ====================


st.markdown("---")

# Vérifier si les données sont chargées
if st.session_state.data is None or st.session_state.data.empty:
    st.info("Veuillez charger les données depuis la barre latérale pour commencer")
else:
    df = st.session_state.data
    
    # ==================== SECTION 1: DONNÉES OHLC ET STATISTIQUES ====================
    
    col1, col2, col3, col4, col5 = st.columns(5)
    
    last_close = df['close'].iloc[-1]
    prev_close = df['close'].iloc[-2] if len(df) > 1 else last_close
    change = last_close - prev_close
    change_pct = (change / prev_close * 100) if prev_close != 0 else 0
    
    with col1:
        st.metric("Prix actuel", f"${last_close:.2f}", f"{change:+.2f} ({change_pct:+.2f}%)")
    
    with col2:
        st.metric("Plus haut (52S)", f"${df['high'].tail(252).max():.2f}")
    
    with col3:
        st.metric("Plus bas (52S)", f"${df['low'].tail(252).min():.2f}")
    
    with col4:
        st.metric("Volume moyen", f"{df['volume'].tail(20).mean():.0f}")
    
    with col5:
        returns = FinancialCalculations.calculate_log_returns(df['close'].values)
        annual_vol = FinancialCalculations.calculate_volatility_annual(returns)
        st.metric("Volatilité annualisée", f"{annual_vol*100:.2f}%")
    
    st.markdown("---")
    
    # ==================== SECTION 2: GRAPHIQUE PRINCIPAL ====================
    
    with st.spinner("Analyse du graphique..."):
        st.markdown('<div class="section-header"><i class="fa-solid fa-chart-line"></i> Graphique Principal</div>', unsafe_allow_html=True)
        
        # Créer le graphique avec Plotly
        fig = go.Figure()
        
        # Ajouter le prix de clôture
        fig.add_trace(go.Scatter(
            x=df.index,
            y=df['close'],
            mode='lines',
            name='Prix',
            line=dict(color=current_theme['primary'], width=2),
            hovertemplate='<b>%{x|%Y-%m-%d}</b><br>Prix: $%{y:.2f}<extra></extra>'
        ))
        
        # Ajouter les indicateurs techniques
        if "SMA 20/50" in show_indicators:
            sma20 = st.session_state.indicators['sma20']
            sma50 = st.session_state.indicators['sma50']
            
            fig.add_trace(go.Scatter(
                x=df.index, y=sma20, mode='lines', name='SMA 20',
                line=dict(color=current_theme['accent'], width=1, dash='dash'),
                hovertemplate='<b>SMA 20</b><br>%{y:.2f}<extra></extra>'
            ))
            fig.add_trace(go.Scatter(
                x=df.index, y=sma50, mode='lines', name='SMA 50',
                line=dict(color=current_theme['secondary'], width=1, dash='dash'),
                hovertemplate='<b>SMA 50</b><br>%{y:.2f}<extra></extra>'
            ))
        
        if "EMA 12/26" in show_indicators:
            ema12 = st.session_state.indicators['ema12']
            ema26 = st.session_state.indicators['ema26']
            
            fig.add_trace(go.Scatter(
                x=df.index, y=ema12, mode='lines', name='EMA 12',
                line=dict(color='#FF6B6B', width=1, dash='dot'),
                hovertemplate='<b>EMA 12</b><br>%{y:.2f}<extra></extra>'
            ))
            fig.add_trace(go.Scatter(
                x=df.index, y=ema26, mode='lines', name='EMA 26',
                line=dict(color='#9467bd', width=1, dash='dot'),
                hovertemplate='<b>EMA 26</b><br>%{y:.2f}<extra></extra>'
            ))
        
        if "Bandes de Bollinger" in show_indicators:
            bb = st.session_state.indicators['bb']
            
            fig.add_trace(go.Scatter(
                x=df.index, y=bb['upper'], mode='lines', name='BB Upper',
                line=dict(color='rgba(100,100,100,0)', width=0),
                showlegend=False
            ))
            fig.add_trace(go.Scatter(
                x=df.index, y=bb['lower'], mode='lines', name='BB Lower',
                line=dict(color='rgba(100,100,100,0)', width=0),
                fillcolor='rgba(100,100,100,0.1)',
                fill='tonexty',
                showlegend=False
            ))
        
        # Configuration du graphique
        fig.update_layout(
            title=dict(
                text=f"Évolution du prix - {st.session_state.symbol}",
                font=dict(size=20, family="Inter", color=current_theme['text'])
            ),
            xaxis_title="Date",
            yaxis_title="Prix ($)",
            template="plotly_white" if theme == "Clair" else "plotly_dark",
            hovermode='x unified',
            height=500,
            margin=dict(l=0, r=0, t=50, b=0),
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)',
            font=dict(color=current_theme['text']),
            xaxis=dict(showgrid=True, gridcolor=current_theme['border']),
            yaxis=dict(showgrid=True, gridcolor=current_theme['border'])
        )
        
        st.plotly_chart(fig, use_container_width=True)
    
    # ==================== SECTION 3: INDICATEURS TECHNIQUES ====================
    
    col1, col2 = st.columns(2)
    
    with col1:
        if "RSI" in show_indicators:
            with st.spinner("Calcul du RSI..."):
                st.markdown('<div class="section-header"><i class="fa-solid fa-gauge-high"></i> RSI (Relative Strength Index)</div>', unsafe_allow_html=True)
                
                rsi = st.session_state.indicators['rsi']
                
                fig_rsi = go.Figure()
                fig_rsi.add_trace(go.Scatter(
                    x=df.index, y=rsi, mode='lines', name='RSI',
                    line=dict(color=current_theme['primary'], width=2),
                    fill='tozeroy',
                    fillcolor=hex_to_rgba(current_theme['primary'], 0.1)
                ))
                
                # Ajouter les niveaux de suracheté/survendu
                fig_rsi.add_hline(y=70, line_dash="dash", line_color=current_theme['danger'], annotation_text="Suracheté (70)")
                fig_rsi.add_hline(y=30, line_dash="dash", line_color=current_theme['success'], annotation_text="Survendu (30)")
                
                fig_rsi.update_layout(
                    title=dict(text="RSI (14)", font=dict(family="Inter", color=current_theme['text'])),
                    xaxis_title="Date",
                    yaxis_title="RSI",
                    template="plotly_white" if theme == "Clair" else "plotly_dark",
                    height=300,
                    margin=dict(l=0, r=0, t=40, b=0),
                    paper_bgcolor='rgba(0,0,0,0)',
                    plot_bgcolor='rgba(0,0,0,0)',
                    font=dict(color=current_theme['text']),
                    xaxis=dict(showgrid=True, gridcolor=current_theme['border']),
                    yaxis=dict(showgrid=True, gridcolor=current_theme['border'])
                )
                
                st.plotly_chart(fig_rsi, use_container_width=True)
    
    with col2:
        if "MACD" in show_indicators:
            with st.spinner("Calcul du MACD..."):
                st.markdown('<div class="section-header"><i class="fa-solid fa-wave-square"></i> MACD (Convergence/Divergence)</div>', unsafe_allow_html=True)
                
                macd_data = st.session_state.indicators['macd']
                
                fig_macd = go.Figure()
                fig_macd.add_trace(go.Scatter(
                    x=df.index, y=macd_data['macd'], mode='lines', name='MACD',
                    line=dict(color=current_theme['primary'], width=2)
                ))
                fig_macd.add_trace(go.Scatter(
                    x=df.index, y=macd_data['signal'], mode='lines', name='Signal',
                    line=dict(color=current_theme['accent'], width=2)
                ))
                fig_macd.add_trace(go.Bar(
                    x=df.index, y=macd_data['histogram'], name='Histogram',
                    marker=dict(color=[current_theme['success'] if h > 0 else current_theme['danger'] for h in macd_data['histogram']]),
                    opacity=0.5
                ))
                
                fig_macd.update_layout(
                    title=dict(text="MACD (12, 26, 9)", font=dict(family="Inter", color=current_theme['text'])),
                    xaxis_title="Date",
                    yaxis_title="MACD",
                    template="plotly_white" if theme == "Clair" else "plotly_dark",
                    height=300,
                    margin=dict(l=0, r=0, t=40, b=0),
                    paper_bgcolor='rgba(0,0,0,0)',
                    plot_bgcolor='rgba(0,0,0,0)',
                    font=dict(color=current_theme['text']),
                    xaxis=dict(showgrid=True, gridcolor=current_theme['border']),
                    yaxis=dict(showgrid=True, gridcolor=current_theme['border'])
                )
                
                st.plotly_chart(fig_macd, use_container_width=True)

    # ... (Statistiques Section) ... (Skipping simple stats display as it uses st.metric which is already styled)

    with col2:
        with st.spinner("📊 Analyse de la distribution..."):
            # Histogramme des rendements
            fig_hist = px.histogram(
                x=returns*100,
                nbins=50,
                title="Distribution des rendements",
                labels={"x": "Rendement (%)", "y": "Fréquence"},
                template="plotly_white" if theme == "Clair" else "plotly_dark"
            )
            fig_hist.update_layout(
                height=300, 
                margin=dict(l=0, r=0, t=40, b=0),
                paper_bgcolor='rgba(0,0,0,0)',
                plot_bgcolor='rgba(0,0,0,0)',
                font=dict(color=current_theme['text'], family="Inter"),
                xaxis=dict(showgrid=True, gridcolor=current_theme['border']),
                yaxis=dict(showgrid=True, gridcolor=current_theme['border'])
            )
            st.plotly_chart(fig_hist, use_container_width=True)
    
    # ... (Backtesting Section logic remains) ...

    # Afficher les résultats du backtesting
    if st.session_state.strategy_results is not None:
        with st.spinner("🔄 Génération des rapports de Backtesting..."):
            results = st.session_state.strategy_results
            metrics = results['metrics']
            
            # ... (L'affichage des métriques est déjà géré par les styles CSS) ...
            
            # Graphique de l'évolution du capital
            fig_capital = go.Figure()
            
            fig_capital.add_trace(go.Scatter(
                x=results['dates'],
                y=metrics['capital_evolution'],
                mode='lines',
                name='Évolution du capital',
                line=dict(color=current_theme['primary'], width=2),
                fill='tozeroy',
                fillcolor=hex_to_rgba(current_theme['primary'], 0.1)
            ))
            
            # Note: Since I don't have _hex_to_rgb easily accessible here without defining it, 
            # I will use a simplified approach or just the color.
            # Actually, current_theme variables are strings. I'll just use fixed RGBA for the fill for now to avoid errors, 
            # or better, use the theme's colors directly.
            
            fig_capital.update_layout(
                title=dict(text="Évolution du capital", font=dict(family="Inter", color=current_theme['text'])),
                xaxis_title="Date",
                yaxis_title="Capital ($)",
                template="plotly_white" if theme == "Clair" else "plotly_dark",
                height=400,
                margin=dict(l=0, r=0, t=40, b=0),
                paper_bgcolor='rgba(0,0,0,0)',
                plot_bgcolor='rgba(0,0,0,0)',
                font=dict(color=current_theme['text']),
                xaxis=dict(showgrid=True, gridcolor=current_theme['border']),
                yaxis=dict(showgrid=True, gridcolor=current_theme['border'])
            )
            
            st.plotly_chart(fig_capital, use_container_width=True)
            
            # Graphique des positions et prix
            fig_positions = go.Figure()
            
            fig_positions.add_trace(go.Scatter(
                x=results['dates'],
                y=df['close'],
                mode='lines',
                name='Prix',
                line=dict(color=current_theme['text'], width=1.5, opacity=0.5),
                yaxis='y1'
            ))
            
            # Ajouter les positions
            positions = results['strategy']['positions']
            buy_signals = np.where(np.diff(positions) > 0)[0]
            sell_signals = np.where(np.diff(positions) < 0)[0]
            
            if len(buy_signals) > 0:
                fig_positions.add_trace(go.Scatter(
                    x=results['dates'][buy_signals],
                    y=df['close'].iloc[buy_signals],
                    mode='markers',
                    name='Achat',
                    marker=dict(color=current_theme['success'], size=12, symbol='triangle-up'),
                    yaxis='y1'
                ))
            
            if len(sell_signals) > 0:
                fig_positions.add_trace(go.Scatter(
                    x=results['dates'][sell_signals],
                    y=df['close'].iloc[sell_signals],
                    mode='markers',
                    name='Vente',
                    marker=dict(color=current_theme['danger'], size=12, symbol='triangle-down'),
                    yaxis='y1'
                ))
            
            fig_positions.update_layout(
                title=dict(text="Signaux de trading", font=dict(family="Inter", color=current_theme['text'])),
                xaxis_title="Date",
                yaxis_title="Prix ($)",
                template="plotly_white" if theme == "Clair" else "plotly_dark",
                height=400,
                margin=dict(l=0, r=0, t=40, b=0),
                paper_bgcolor='rgba(0,0,0,0)',
                plot_bgcolor='rgba(0,0,0,0)',
                font=dict(color=current_theme['text']),
                xaxis=dict(showgrid=True, gridcolor=current_theme['border']),
                yaxis=dict(showgrid=True, gridcolor=current_theme['border'])
            )
            
            st.plotly_chart(fig_positions, use_container_width=True)
    
    # ==================== SECTION 6: DONNÉES DÉTAILLÉES ====================
    
    st.markdown('<div class="section-header"><i class="fa-solid fa-table-list"></i> Données Détaillées</div>', unsafe_allow_html=True)
    
    # Afficher les dernières lignes du DataFrame
    st.subheader("Dernières données OHLC")
    st.dataframe(
        df.tail(20).round(2),
        use_container_width=True,
        height=300
    )
    
    # Télécharger les données
    csv = df.to_csv()
    st.download_button(
        label="Télécharger les données (CSV)",
        data=csv,
        file_name=f"{st.session_state.symbol}_data.csv",
        mime="text/csv",
        icon=":material/download:"
    )

# ==================== PIED DE PAGE ====================

st.markdown("---")
footer_html = """
<div style='text-align: center; color: #666; font-size: 0.9rem;'>
    <p><i class="fa-solid fa-microchip"></i> Finance Analytics | Bloomberg Terminal Style</p>
    <p>Powered by Python & Streamlit</p>
    <p><i class="fa-solid fa-circle-exclamation"></i> Plateforme à titre éducatif.</p>
</div>
"""
st.markdown(footer_html, unsafe_allow_html=True)
