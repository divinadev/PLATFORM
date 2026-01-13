# Documentation Fonctionnelle - Finance Analytics Platform (V1.3)

Cette plateforme est un outil d'analyse financière de précision conçu pour le trading et l'analyse de données OHLC (Open, High, Low, Close).

## 1. Architecture Projectuelle
L'application repose sur une structure modulaire pour séparer la logique de calcul, la récupération de données et l'interface :
*   **`app.py`** : Interface utilisateur Streamlit et orchestrateur.
*   **`utils/data_fetcher.py`** : Gestionnaire de connexions API (Binance, Yahoo Finance) et lecture CSV.
*   **`utils/financial_calculations.py`** : Moteur mathématique (RSI Wilder, Volatilité, MACD, Backtesting).
*   **`assets/style.css`** : Charte graphique et injection de thèmes dynamiques.

## 2. Fonctionnement du Moteur Financier
### Précision Institutionnelle
*   **RSI (Wilder's Smoothing)** : Implémente la méthode de lissage de J. Welles Wilder, supérieure à la SMA classique pour lisser les bruits de marché.
*   **Volatilité Annualisée** : Calculée avec Bessel's correction (`ddof=1`) pour une précision statistique optimale sur les échantillons de données.
*   **MACD** : Convergence et divergence de moyennes mobiles avec ligne de signal et histogramme dynamique.

## 3. Interface Utilisateur (UX/UI)
*   **Design Bloomberg Terminal** : Utilisation d'une charte Émeraude/Or haute fidélité.
*   **Iconographie Professionnelle** : Intégration de FontAwesome 6 pour une navigation sobre et institutionnelle.
*   **Mode Sombre/Clair** : Toggle switch dynamique avec injection de variables CSS en temps réel.

## 4. Guide d'Utilisation
1.  **Source** : Sélectionnez Binance (Crypto), Yahoo Finance (Actions/Indices) ou un fichier CSV.
2.  **Période** : Définissez la plage de dates.
3.  **Analyse** : Les graphiques Plotly permettent un survol précis et un zoom sur les zones d'intérêt.
4.  **Export** : Toutes les données calculées sont exportables au format CSV.

---
*Fiabilité. Précision. Performance.*
