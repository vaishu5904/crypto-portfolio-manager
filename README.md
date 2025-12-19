# Crypto Portfolio Manager – CoinVision 🚀

Crypto Portfolio Manager (CoinVision) is a web-based application that allows users to track, manage, and analyze their cryptocurrency investments in real time.
---

## Project Overview

CoinVision helps users manage their crypto investments from a single dashboard. Users can add cryptocurrencies, track live prices, view profit or loss, manage multiple wallets, and visualize portfolio performance. The application fetches live market data using the CoinGecko API and presents it in a clean, user-friendly dashboard.

---

### 🌟 Key Features

* **Real-Time Tracking:** Integration with **CoinGecko API** for live price updates and 24h changes.
* **Multi-Wallet Management:** Organise assets across different wallets (e.g., Cold Storage, Exchange, Trading).
* **Advanced Analytics:** Automatic calculation of **ROI**, **Total P/L**, and **Volatility**.
* **Visual Insights:** Interactive charts for Asset Allocation and Performance.
* **Smart Alerts:** Price alert system with custom triggers (Above/Below target).
* **Data Portability:** Full **CSV Import/Export** support for easy migrations.
* **Responsive UI:** Optimized for all screen sizes using Bootstrap 5.


## 🚀 System Capabilities

- Supports multiple users with separate portfolios and authentication.
- Efficient handling of large datasets using SQLite and optimized queries.
- Modular backend services for scalability and maintainability.
- Stateless Flask architecture suitable for future cloud deployment.

## 🎯 Core Functional Scope

- Portfolio tracking with real-time market prices.
- Automatic profit/loss and ROI calculations.
- Historical portfolio value tracking.
- Daily profit/loss timeline visualization.
- Wallet-based asset organization.
- Alert-based monitoring for price thresholds.

---
## Tech Stack Used

### Frontend
- HTML5
- CSS3
- Bootstrap 5
- JavaScript

### Backend
- Python
- Flask

### Database
- SQLite3

### API
- CoinGecko API (for live cryptocurrency data)

**Libraries** 
- Pandas, Matplotlib, Requests 

---

## 📂 Project Structure

The project follows a modular architecture to separate logic from presentation:

* **`/backend`**: Contains the core Flask application (`app.py`) and specialized services for alerts, portfolio calculations, and data fetching.
* **`/frontend`**: 
    * `/templates`: All Jinja2 HTML files for the dashboard and authentication.
    * `/static`: CSS, JavaScript, and the `/charts` folder where performance graphs are generated.
* **`/data`**: Stores the SQLite databases (`history.db`, `portfolio.db`) and CSV history files.
* **`/docs`**: Contains Agile documentation and dated sprint logs.

---
## 🗄️ Data Handling & Persistence

- User data, portfolios, wallets, and alerts are stored using SQLite databases.
- Historical portfolio values are recorded for trend analysis.
- CSV import/export allows offline data management and backup.
- Chart images are generated dynamically and stored in the static directory.


## 📂 Project Documentation (Agile Docs)
This project follows Agile development practices. Detailed records of the development process can be found in the /docs folder:

Sprint Logs: Chronological record of project milestones and weekly progress.

Issues and Fixes: Documentation of technical challenges (like the Z-index modal layering issue) and their specific solutions.

Final Summary: A high-level overview of the project's success and key learning outcomes.

## ⚙️ Setup & Installation

1.  **Clone the Repository:**
    ```bash
    git clone https://github.com/vaishu5904/crypto-portfolio-manager.git
    cd CryptoPortfolioManager
    ```

2.  **Install Required Dependencies:**
    ```bash
    pip install -r requirements.txt
    ```

3.  **Run the Application:**
    ```bash
    python backend/app.py
    ```

4.  **Access the Dashboard:**
    Navigate to `http://127.0.0.1:5000` in your web browser.

---

## 🔮 Limitations & Future Enhancements

### Current Limitations
- Live market pulse is refreshed on page load (no background scheduler).
- Tax calculation tools are not included in the current version.
- Exchange API trading is not enabled (read-only tracking).

### Future Enhancements
- Automated daily history logging using schedulers.
- Multi-exchange API integration (Binance, Coinbase).
- Tax reporting tools (FIFO/LIFO).
- Mobile app version.
- Cloud deployment with user authentication (AWS / Render).


## 📝 License

This project is licensed under the MIT License.  
See the LICENSE file for full license text.

