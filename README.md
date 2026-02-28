# Binance Futures Testnet — Trading Bot 🤖

A simplified Python trading bot for placing **Market**, **Limit**, and **Stop-Limit** orders on Binance Futures Testnet (USDT-M).

![Python](https://img.shields.io/badge/Python-3.8+-blue?logo=python&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-green)

---

## Features

- ✅ **Market & Limit orders** on Binance Futures Testnet
- ✅ **Stop-Limit orders** (bonus)
- ✅ **BUY / SELL** side support
- ✅ **CLI with argparse** — direct command-line flags
- ✅ **Interactive mode** — guided menu-driven order placement (bonus)
- ✅ **Account balance** viewer
- ✅ Structured logging to file (`logs/trading_bot.log`)
- ✅ Colored console output
- ✅ Input validation with clear error messages
- ✅ Exception handling (API errors, network failures, invalid input)

---

## Project Structure

```
trading_bot/
├── bot/
│   ├── __init__.py          # Package marker
│   ├── client.py            # Binance REST API client (HMAC signing, requests)
│   ├── orders.py            # Order placement logic & response formatting
│   ├── validators.py        # Input validation for all order parameters
│   └── logging_config.py    # Rotating file handler + colored console logger
├── logs/
│   └── trading_bot.log      # Auto-generated log file
├── cli.py                   # CLI entry point (argparse + interactive mode)
├── .env.example             # Template for API credentials
├── .gitignore
├── requirements.txt
└── README.md
```

---

## Setup

### 1. Clone the repository

```bash
git clone https://github.com/Onkar-nst/Binance-Futures-Testnet.git
cd Binance-Futures-Testnet
```

### 2. Create a virtual environment (recommended)

```bash
python3 -m venv .venv
source .venv/bin/activate        # macOS/Linux
# .venv\Scripts\activate         # Windows
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure API credentials

1. Register at [Binance Futures Testnet](https://testnet.binancefuture.com).
2. Generate your API Key and Secret.
3. Create a `.env` file from the template:

```bash
cp .env.example .env
```

4. Edit `.env` and paste your credentials:

```
BINANCE_API_KEY=your_api_key_here
BINANCE_API_SECRET=your_api_secret_here
```

---

## Usage

### Place a Market Order

```bash
python cli.py order --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001
```

### Place a Limit Order

```bash
python cli.py order --symbol ETHUSDT --side SELL --type LIMIT --quantity 0.01 --price 3000
```

### Place a Stop-Limit Order (Bonus)

```bash
python cli.py order --symbol BTCUSDT --side SELL --type STOP_LIMIT --quantity 0.001 --price 90000 --stop-price 91000
```

### Interactive Mode (Bonus)

```bash
python cli.py interactive
```

This launches a guided menu where you enter order parameters step by step with confirmation before execution.

### Check Account Balance

```bash
python cli.py account
```

### View Help

```bash
python cli.py --help
python cli.py order --help
```

---

## Example Output

### Market Order

```
╔══════════════════════════════════════════════════════╗
║     Binance Futures Testnet — Trading Bot  v1.0     ║
╚══════════════════════════════════════════════════════╝

┌─────────────────────────────────────────┐
│          ORDER REQUEST SUMMARY           │
├─────────────────────────────────────────┤
│  Symbol     :  BTCUSDT                  │
│  Side       :  BUY                      │
│  Type       :  MARKET                   │
│  Quantity   :  0.001                    │
└─────────────────────────────────────────┘

┌─────────────────────────────────────────┐
│         ORDER RESPONSE DETAILS           │
├─────────────────────────────────────────┤
│  Order ID   :  123456789                │
│  Symbol     :  BTCUSDT                  │
│  Side       :  BUY                      │
│  Type       :  MARKET                   │
│  Status     :  FILLED                   │
│  Orig Qty   :  0.001                    │
│  Exec Qty   :  0.001                    │
│  Avg Price  :  95432.50                 │
└─────────────────────────────────────────┘

✅ Order placed successfully! Order ID: 123456789
```

---

## Logging

All API requests, responses, and errors are logged to `logs/trading_bot.log` with the format:

```
[2026-02-28 14:30:00] [INFO    ] [trading_bot.client] Placing BUY MARKET order → BTCUSDT qty=0.001
[2026-02-28 14:30:01] [DEBUG   ] [trading_bot.client] RESPONSE [200] {...}
```

Log files rotate automatically at 5 MB with 3 backups.

---

## Assumptions

1. **Testnet only** — All API calls target `https://testnet.binancefuture.com`. No real funds are used.
2. **USDT-M Futures** — The bot uses the USDT-margined futures endpoints (`/fapi/v1/`).
3. **No websocket** — All interactions are REST-based (no streaming).
4. **Default time-in-force** — Limit orders use `GTC` (Good Till Cancelled) by default.
5. **Stop-Limit mapping** — The `STOP_LIMIT` type is sent as Binance's `STOP` order type.
6. **Symbol format** — Symbols must be uppercase alphabetic strings (e.g., `BTCUSDT`).

---

## Tech Stack

| Component        | Technology          |
| ---------------- | ------------------- |
| Language         | Python 3.8+         |
| HTTP Client      | `requests`          |
| Config           | `python-dotenv`     |
| CLI              | `argparse`          |
| Console Colors   | `colorama`          |
| API Auth         | HMAC-SHA256 signing |

---

## License

MIT
