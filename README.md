# Binance Futures Testnet Trading Bot

A production-quality Python command-line interface (CLI) bot designed to place MARKET and LIMIT orders on the Binance Futures Testnet. Built with modern Python, utilizing the `uv` package manager and `python-binance` wrapper.

---

## Features

- **Binance Futures Testnet Integration:** Safely test trading strategies with mock funds without risk.
- **MARKET and LIMIT Orders:** Full support for `BUY` and `SELL` side executions.
- **Robust Argument Parsing & Normalization:** Standard argparse configuration with case-insensitive input handling.
- **Detailed Input Validation:** Strict input checks ensuring safety (positive numbers, symbol validation, side and type checks).
- **Graceful Error Handling:** Translates complex Binance API/network errors into clean, readable terminal outputs without exposing internal stack traces.
- **File-based Logging:** Appends all request payloads, API responses, validation checks, and exceptions to a file for auditing.
- **Dry-run Mode (`--dry-run`):** Validate and preview order details safely without initiating real-time API transactions.
- **Order Retrieval (`--list-orders`):** Fetch and list previously placed orders (open, filled, canceled) directly from the Binance Futures Testnet API.

---

## Project Structure

```text
trading-bot/
├── bot/
│   ├── __init__.py          # Bot package initialization
│   ├── client.py            # Binance Futures Testnet API Client wrapper
│   ├── logging_config.py    # Local file-based logging configurations
│   ├── orders.py            # Order placement orchestrators
│   └── validators.py        # Request schemas and criteria validators
├── logs/
│   └── trading.log          # Application operation logs
├── .env.example             # Env variables template
├── README.md                # Documentation guide
├── cli.py                   # Main CLI entrypoint
├── pyproject.toml           # Project metadata and dependencies
└── uv.lock                  # UV lockfile containing pinned dependencies
```

---

## Installation

This project requires **Python 3.11+** and the **`uv`** package manager.

1. **Clone the repository** (or navigate to the project directory):

   ```bash
   cd trading-bot
   ```

2. **Sync the project dependencies** using `uv`:

   ```bash
   uv sync
   ```

   This will automatically create a virtual environment (`.venv`) and install the required libraries like `python-binance` and `python-dotenv`.

---

## Setup & Environment Variables

To make live calls to the Binance Futures Testnet, configure your credentials in a `.env` file:

1. Copy `.env.example` to `.env`:

   ```bash
   cp .env.example .env
   ```

2. Open `.env` and fill in your Binance Futures Testnet API key and Secret key:

   ```env
   BINANCE_API_KEY=your_futures_testnet_api_key
   BINANCE_SECRET_KEY=your_futures_testnet_secret_key
   ```

> [!NOTE]
> Make sure to get your API keys specifically from the [Binance Futures Testnet](https://testnet.binancefuture.com) dashboard, as live account API keys will not work.

---

## Usage & Examples

Run the bot with `uv run python cli.py` followed by the required parameters.

### Arguments

- `--symbol`: Trading symbol pair (e.g. `BTCUSDT`). *Required*.
- `--side`: Order side (`BUY` or `SELL`, case-insensitive). *Required*.
- `--type`: Order type (`MARKET` or `LIMIT`, case-insensitive). *Required*.
- `--quantity`: Size/quantity of the asset to trade (positive float). *Required*.
- `--price`: Order price (positive float). *Required only for LIMIT orders*.
- `--dry-run`: Performs validation and displays the order outline without calling the Binance network.
- `--list-orders`: Lists the last 15 open, filled, or canceled orders for the specified symbol.
- `--cancel-order`: Cancels an active placed order by its order ID (requires `--symbol`).

---

### Dry-Run Execution (Safe Testing)

Use `--dry-run` to preview validation and execution results:

#### Example MARKET BUY order

```bash
uv run python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001 --dry-run
```

#### Example LIMIT SELL order

```bash
uv run python cli.py --symbol BTCUSDT --side SELL --type LIMIT --quantity 0.001 --price 62500 --dry-run
```

---

### Live Execution

Once `.env` is configured with valid Futures Testnet keys, execute real orders:

#### Example MARKET BUY order

```bash
uv run python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001
```

#### Example LIMIT BUY order

```bash
uv run python cli.py --symbol BTCUSDT --side BUY --type LIMIT --quantity 0.001 --price 58000
```

#### Example Querying Placed Orders

To list placed orders for `BNBUSDT`:
```bash
uv run python cli.py --symbol BNBUSDT --list-orders
```

#### Example Cancelling an Order

To cancel a placed order, you must provide both the `--symbol` (required by the Binance API to locate the order) and the `--cancel-order` ID:

```bash
uv run python cli.py --symbol BTCUSDT --cancel-order 14481574889
```

---

## CLI Outputs

### Order Request Output

Before placing the order, the CLI prints the request details:

```text
=== ORDER REQUEST ===
Symbol: BTCUSDT
Side: BUY
Type: MARKET
Quantity: 0.001
Price: N/A
```

### Order Success Output

After execution, the CLI prints the response data:

```text
=== ORDER RESPONSE ===
Order ID: 1234567890
Status: FILLED
Executed Quantity: 0.001
Average Price: 68420.5

Order placed successfully
```

---

## Error Handling

All potential runtime failures are handled gracefully. Standard stack traces are suppressed in the terminal for user readability but are stored in full inside `logs/trading.log`.

Common errors you might encounter:

- **Validation Error:** Occurs if you provide invalid CLI inputs (e.g. negative quantity or missing price for LIMIT orders).
- **Binance API Error:** Occurs when Binance rejects the request (e.g. invalid API key, insufficient margin, or invalid order specifications).
- **Network Error:** Occurs if there is an internet connection issue.
- **Unexpected Exception:** Catch-all for any other system errors.

Example validation failure output:

```text
Validation Error: Price is mandatory for LIMIT orders.
Final order status: FAILED
```

---

## Logging

Every action is logged to `logs/trading.log`. Logs contain timestamps, log levels, and status outputs. 

Example content of `logs/trading.log`:

```text
2026-06-08 12:02:04 - INFO - Sending MARKET BUY order BTCUSDT qty=0.001
2026-06-08 12:02:04 - INFO - Order placed successfully (DRY RUN) - ID: 999999999, Status: FILLED, Executed Qty: 0.001, Avg Price: 0.0
2026-06-08 12:02:12 - ERROR - Validation Error: Price is mandatory for LIMIT orders.
```

---

## Assumptions

1. **Time in Force for LIMIT orders:** Binance Futures requires `timeInForce` for limit orders. This bot defaults to **GTC** (Good 'Til Cancelled).
2. **Case Normalization:** Symbol, side, and type arguments are accepted in any case configuration but normalized to uppercase internally for compatibility with Binance endpoints.
3. **Dry Run API Keys:** In `--dry-run` mode, API key validation is completely bypassed so users can verify arguments and configuration offline.
