# � Finance Analytics Platform (V1.3)

Une plateforme d'analyse financière haute fidélité inspirée de **Binance** et du **Bloomberg Terminal**. Cet outil permet une analyse technique précise et un backtesting de stratégies avec une interface premium.

## 🌟 Points Forts

- **💎 Interface Premium** : Design moderne avec charte graphique Émeraude/Or, mode sombre/clair dynamique et iconographie vectorielle via FontAwesome 6.
- **🧮 Précision Institutionnelle** : Algorithmes affinés utilisant la méthode de Wilder pour le RSI et Bessel's correction pour la volatilité.
- **📊 Visualisations Interactives** : Graphiques Plotly haute performance avec intégration transparente des thèmes.
- **🚀 Performance** : Affichage progressif des données et indicateurs pour une expérience utilisateur fluide.

## 🚀 Fonctionnalités Clés

- **Sources de données multiples** : Binance API (Crypto), Yahoo Finance (Actions/Indices), Import CSV.
- **Indicateurs Techniques Professionnels** :
  - SMA (20/50), EMA (12/26)
  - RSI de Wilder (Précision TradingView)
  - MACD (Convergence/Divergence)
  - Bandes de Bollinger (Régression dynamique)
- **Moteur de Backtesting** : Simulation de stratégies avec frais, capital initial et métriques de performance (Yield, Sharpe, Drawdown).

## 📁 Structure du Projet

```
plateforme/
├── app.py                          # Orchestrateur & UI Streamlit
├── assets/
│   └── style.css                   # Charte graphique externe
├── utils/
│   ├── __init__.py                 # Initialisation package
│   ├── data_fetcher.py             # Acquisition de données API/CSV
│   └── financial_calculations.py   # Moteur mathématique & Backtesting
├── DOCUMENTATION.md                # Guide technique complet
├── TERMS_AND_PRIVACY.md            # Mentions légales & Confidentialité
├── requirements.txt                # Dépendances du projet
└── README.md                       # Présentation globale
```

## 🛠️ Installation & Lancement

1. **Installer les dépendances**
   ```bash
   pip install -r requirements.txt
   ```

2. **Lancer l'application**
   ```bash
   streamlit run app.py
   ```

## 📖 Documentation Additionnelle

- **[Fonctionnement détaillé](DOCUMENTATION.md)** : Architecture technique et algorithmes.
- **[Termes et Confidentialité](TERMS_AND_PRIVACY.md)** : Protection des données et avertissements financiers.

## ⚠️ Avertissement Financier

Cette plateforme est à **titre éducatif uniquement**. Le trading d'actifs comporte des risques. Les concepteurs ne sont pas responsables des pertes financières liées à l'utilisation de cet outil.

---
*Fiabilité. Précision. Performance.*
