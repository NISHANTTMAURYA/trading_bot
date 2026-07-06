# Binance Futures Testnet Trading Bot

A clean, modular, and lightweight Python-based CLI application designed to place orders on the **Binance Futures Testnet (USDT-M)**. This bot is built using the official `python-binance` library wrapper with custom error handling, strict validation, and comprehensive logging.

## Features

- **Core Order Types Supported**:
  - `MARKET` (BUY/SELL)
  - `LIMIT` (BUY/SELL)
- **Bonus Order Types Supported**:
  - `STOP_MARKET` (BUY/SELL)
  - `STOP_LIMIT` (BUY/SELL)
- **Automatic Clock Sync**: Dynamically queries the Binance server time to calculate system offset, avoiding the common `-1021 INVALID_TIMESTAMP` error.
- **Strict Validation**: Performs checks on inputs (quantities, prices, stop prices) before making API calls.
- **Clean Logging**: Logs all requests, responses, payloads, and exception traces to `bot.log`.
- **Zero-Dependency CLI**: Built with Python's native `argparse` module for standard and explainable argument parsing.

---

## Project Structure

```text
trading_bot/
│
├── trading_bot/
│   ├── __init__.py
│   └── bot/
│       ├── __init__.py
│       ├── client.py          # Binance Futures REST Client (HMAC signature & clock sync)
│       ├── orders.py          # Order placement mapping and response parser
│       ├── validators.py      # Input validators (symbol, side, quantity, prices)
│       └── logging_config.py  # File & console logging configurations
│
├── cli.py                     # CLI Entry point
├── bot.log                    # Local log file (auto-generated)
├── .env                       # API Credentials file (user-created)
├── .env.example               # Template for credentials
└── requirements.txt           # Project dependencies
```

---

## Execution Flow

Below is the flowchart showing how control moves through the files and functions when you place an order:

```mermaid
flowchart TD
    A[User triggers CLI] -->|runs command| B(cli.py: main)
    B -->|1. Parse CLI arguments| C(cli.py: argparse)
    B -->|2. Load credentials| D(cli.py: load_dotenv)
    B -->|3. Setup logging| E(trading_bot/bot/logging_config.py: setup_logging)
    B -->|4. Validate inputs| F(trading_bot/bot/validators.py: validate_order_inputs)
    
    B -->|5. Initialize Client| G(trading_bot/bot/client.py: BinanceFuturesClient)
    G -->|sync clock offset| H(trading_bot/bot/client.py: sync_time)
    
    B -->|6. Place Order| I(trading_bot/bot/orders.py: place_futures_order)
    
    I -->|If MARKET / LIMIT| J(trading_bot/bot/client.py: create_order)
    I -->|If STOP_MARKET / STOP_LIMIT| K(trading_bot/bot/client.py: create_algo_order)
    
    J -->|REST Request| L[Binance USDS-M Futures API]
    K -->|REST Request| L
    
    L -->|JSON Response| I
    I -->|Return raw response| B
    
    B -->|7. Parse fields| M(trading_bot/bot/orders.py: parse_order_response)
    B -->|8. Output summary to console| N[Print details to Terminal]
    B -->|9. Write to log file| O[(bot.log)]
```

---

## Setup Instructions

### 1. Prerequisites
- Python 3.8 or higher.
- A Binance Futures Testnet account. If you don't have one, register at [testnet.binancefuture.com](https://testnet.binancefuture.com).

### 2. Install Dependencies
It is recommended to install dependencies inside a virtual environment:

```bash
# Create a virtual environment
python3 -m venv venv

# Activate the virtual environment
# On macOS/Linux:
source venv/bin/activate
# On Windows:
# venv\Scripts\activate

# Install requirements
pip install -r requirements.txt
```

### 3. Add API Credentials
1. Generate an API Key and Secret Key from the **API Key** tab on the Binance Futures Testnet interface.
2. Create a `.env` file in the root of the project directory (use `.env.example` as a reference):

```env
BINANCE_API_KEY=your_binance_testnet_api_key
BINANCE_API_SECRET=your_binance_testnet_api_secret
```

---

## How to Run Examples

Below are standard examples of placing both **BUY** and **SELL** orders.

### 1. MARKET Orders
Places an immediate market order.

* **MARKET BUY** (buy `0.001` BTC immediately):
  ```bash
  python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001
  ```
* **MARKET SELL** (sell `0.001` BTC immediately):
  ```bash
  python cli.py --symbol BTCUSDT --side SELL --type MARKET --quantity 0.001
  ```

### 2. LIMIT Orders
Places an order that waits in the order book until your price target is met.

* **LIMIT BUY** (buy `0.001` BTC at `$55,000` USDT):
  ```bash
  python cli.py --symbol BTCUSDT --side BUY --type LIMIT --quantity 0.001 --price 55000
  ```
* **LIMIT SELL** (sell `0.001` BTC at `$75,000` USDT):
  ```bash
  python cli.py --symbol BTCUSDT --side SELL --type LIMIT --quantity 0.001 --price 75000
  ```

### 3. STOP_MARKET Orders (Bonus)
Triggers a market order once the price touches your trigger (stop) price.

* **STOP_MARKET BUY** (trigger buy at `$68,000` USDT):
  ```bash
  python cli.py --symbol BTCUSDT --side BUY --type STOP_MARKET --quantity 0.001 --stop-price 68000
  ```
* **STOP_MARKET SELL** (trigger sell/stop-loss at `$58,000` USDT):
  ```bash
  python cli.py --symbol BTCUSDT --side SELL --type STOP_MARKET --quantity 0.001 --stop-price 58000
  ```

### 4. STOP_LIMIT Orders (Bonus)
Triggers a limit order once the price touches your trigger (stop) price.

* **STOP_LIMIT BUY** (trigger at `$68,000` USDT, place limit buy at `$60,000` USDT):
  ```bash
  python cli.py --symbol BTCUSDT --side BUY --type STOP_LIMIT --quantity 0.001 --price 60000 --stop-price 68000
  ```
* **STOP_LIMIT SELL** (trigger at `$58,000` USDT, place limit sell at `$57,000` USDT):
  ```bash
  python cli.py --symbol BTCUSDT --side SELL --type STOP_LIMIT --quantity 0.001 --price 57000 --stop-price 58000
  ```

---

## Running Tests

The project includes a comprehensive suite of unit tests covering input validations, HMAC signature generation, order response parsing, and dynamic endpoint routing.

To run the test suite, execute the following command from the project root directory:
```bash
python -m unittest discover -s tests
```

---

## Design Assumptions & Key Implementation Choices

1. **Standard Library Wrapper**: The project utilizes the popular and verified `python-binance` library to interact with the exchange API. We wrapped it inside a clean custom client (`client.py`) to manage connection variables, translate API exceptions to custom types, and retain compatibility with our CLI.
2. **Dynamic Server Time Synchronization**: On startup, the wrapper client measures ping latency, queries server time, and updates the library's `lib_client.timestamp_offset` dynamically, preventing local clock drift from triggering `-1021 INVALID_TIMESTAMP` failures.
3. **Algo Order Integration**: Automatically handles routing stop order parameters using `futures_create_algo_order` instead of standard `futures_create_order` calls to remain compliant with Binance's recent Algo service migrations (preventing error `-4120`).
4. **Environment Parsing**: Handled via a simple, built-in string parser in `cli.py` to load `.env` variables cleanly, avoiding external dotenv dependencies.
5. **No Noise Console Log**: Detailed system logs (request payloads, success signatures, full JSON blocks) are piped to `bot.log`, keeping the console output exclusively formatted as structured summaries.
