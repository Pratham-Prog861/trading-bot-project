import sys
import logging
import argparse
from typing import NoReturn

import requests

from bot.logging_config import setup_logging
from bot.validators import validate_order_inputs, ValidationError
from bot.client import BinanceFuturesClient, BinanceClientError
from bot.orders import place_market_order, place_limit_order

# Get logger configured in logging_config
logger = logging.getLogger("trading_bot")

def handle_error(error_type: str, friendly_msg: str, detail_msg: str, exit_code: int = 1) -> NoReturn:
    """
    Utility to log errors and print clean, user-friendly messages to stdout/stderr.
    Prevents leaking of raw stack traces.
    """
    logger.error("%s: %s", error_type, detail_msg)
    print(f"{error_type}: {friendly_msg}", file=sys.stderr)
    print("Final order status: FAILED", file=sys.stderr)
    sys.exit(exit_code)

def main() -> None:
    # Initialize the logging framework to logs/trading.log
    setup_logging()

    parser = argparse.ArgumentParser(
        description="Binance Futures Testnet Trading Bot CLI wrapper.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter
    )
    parser.add_argument(
        "--symbol",
        type=str,
        required=True,
        help="Trading pair symbol (e.g. BTCUSDT)"
    )
    parser.add_argument(
        "--side",
        type=str,
        required=False,
        default=None,
        help="Order side (BUY or SELL)"
    )
    parser.add_argument(
        "--type",
        type=str,
        required=False,
        default=None,
        help="Order type (MARKET or LIMIT)"
    )
    parser.add_argument(
        "--quantity",
        type=float,
        required=False,
        default=None,
        help="Quantity to buy or sell"
    )
    parser.add_argument(
        "--price",
        type=float,
        default=None,
        help="Order price (mandatory for LIMIT orders)"
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Validate inputs and print details without making actual API calls"
    )
    parser.add_argument(
        "--list-orders",
        action="store_true",
        help="List placed orders for the specified symbol"
    )
    parser.add_argument(
        "--cancel-order",
        type=str,
        default=None,
        help="Cancel a placed order by its order ID (requires --symbol)"
    )

    args = parser.parse_args()

    # If listing orders is requested, retrieve them and exit
    if args.list_orders:
        symbol = args.symbol.strip().upper() if args.symbol else ""
        if not symbol:
            print("Error: --symbol is required to list orders.", file=sys.stderr)
            sys.exit(1)

        from binance.exceptions import BinanceAPIException
        from datetime import datetime

        try:
            client_wrapper = BinanceFuturesClient()
            raw_client = client_wrapper.get_raw_client()
            
            # Fetch all orders (includes open, filled, canceled) with 60s recvWindow
            orders = raw_client.futures_get_all_orders(symbol=symbol, recvWindow=60000)
            
            if not orders:
                print(f"No orders found for symbol {symbol}.")
                return
                
            print(f"=== PLACED ORDERS FOR {symbol} ===")
            print(f"{'Order ID':<15} | {'Type':<8} | {'Side':<5} | {'Status':<10} | {'Price':<10} | {'Orig Qty':<9} | {'Exec Qty':<9} | {'Avg Price':<10} | {'Time'}")
            print("-" * 105)
            
            # Show the last 15 orders so the terminal is not overwhelmed
            for order in orders[-15:]:
                order_id = order.get("orderId", "N/A")
                o_type = order.get("type", "N/A")
                o_side = order.get("side", "N/A")
                status = order.get("status", "N/A")
                price = order.get("price", "0.0")
                orig_qty = order.get("origQty", "0.0")
                exec_qty = order.get("executedQty", "0.0")
                avg_price = order.get("avgPrice", "0.0")
                
                time_ms = order.get("time", 0)
                time_str = datetime.fromtimestamp(time_ms / 1000.0).strftime('%Y-%m-%d %H:%M:%S') if time_ms else "N/A"
                
                print(f"{order_id:<15} | {o_type:<8} | {o_side:<5} | {status:<10} | {price:<10} | {orig_qty:<9} | {exec_qty:<9} | {avg_price:<10} | {time_str}")
                
        except BinanceAPIException as bae:
            handle_error("Binance API Error", bae.message, f"code={bae.code}, message={bae.message}")
        except BinanceClientError as bce:
            handle_error("Binance Client Error", str(bce), str(bce))
        except Exception as e:
            logger.exception("Unexpected exception while listing orders")
            print(f"Error: Failed to retrieve orders: {e}", file=sys.stderr)
            sys.exit(1)
            
        return

    # If canceling order is requested, cancel and exit
    if args.cancel_order:
        symbol = args.symbol.strip().upper() if args.symbol else ""
        if not symbol:
            print("Error: --symbol is required to cancel an order.", file=sys.stderr)
            sys.exit(1)

        from binance.exceptions import BinanceAPIException

        try:
            client_wrapper = BinanceFuturesClient()
            raw_client = client_wrapper.get_raw_client()
            
            # Log cancel request
            logger.info("Canceling order ID %s for symbol %s", args.cancel_order, symbol)

            # Cancel order (includes 60s recvWindow)
            response = raw_client.futures_cancel_order(
                symbol=symbol,
                orderId=args.cancel_order,
                recvWindow=60000
            )
            
            print("=== CANCEL ORDER RESPONSE ===")
            print(f"Order ID: {response.get('orderId', 'N/A')}")
            print(f"Symbol: {response.get('symbol', 'N/A')}")
            print(f"Status: {response.get('status', 'N/A')}")
            print()
            print("Order canceled successfully")

            # Log cancel response
            logger.info(
                "Order canceled successfully - ID: %s, Symbol: %s, Status: %s",
                response.get('orderId', 'N/A'), response.get('symbol', 'N/A'), response.get('status', 'N/A')
            )
                
        except BinanceAPIException as bae:
            handle_error("Binance API Error", bae.message, f"code={bae.code}, message={bae.message}")
        except BinanceClientError as bce:
            handle_error("Binance Client Error", str(bce), str(bce))
        except Exception as e:
            logger.exception("Unexpected exception while canceling order")
            print(f"Error: Failed to cancel order: {e}", file=sys.stderr)
            sys.exit(1)
            
        return

    # If placing order, enforce other required fields
    if not args.list_orders and not args.cancel_order:
        if args.side is None or args.type is None or args.quantity is None:
            parser.error("the following arguments are required for placing orders: --side, --type, --quantity")

    # 1. Validation Layer
    try:
        symbol, side, order_type, quantity, price = validate_order_inputs(
            symbol=args.symbol,
            side=args.side,
            order_type=args.type,
            quantity=args.quantity,
            price=args.price
        )
    except ValidationError as ve:
        handle_error("Validation Error", str(ve), str(ve))

    # 2. Before Placement: Print Request Details to Terminal
    print("=== ORDER REQUEST ===")
    print(f"Symbol: {symbol}")
    print(f"Side: {side}")
    print(f"Type: {order_type}")
    print(f"Quantity: {quantity}")
    print(f"Price: {price if price is not None else 'N/A'}")
    print()

    # Log request start
    logger.info("Sending %s %s order %s qty=%s", order_type, side, symbol, quantity)

    # 3. Dry-Run Handling
    if args.dry_run:
        mock_order_id = 999999999
        mock_status = "FILLED" if order_type == "MARKET" else "NEW"
        # For dry-run MARKET orders, average price is mocked as N/A or a placeholder
        mock_avg_price = price if order_type == "LIMIT" else 0.0

        print("=== ORDER RESPONSE ===")
        print(f"Order ID: {mock_order_id}")
        print(f"Status: {mock_status}")
        print(f"Executed Quantity: {quantity}")
        print(f"Average Price: {mock_avg_price if mock_avg_price else 'N/A'}")
        print()
        print("Order placed successfully (DRY RUN)")

        logger.info(
            "Order placed successfully (DRY RUN) - ID: %s, Status: %s, Executed Qty: %s, Avg Price: %s",
            mock_order_id, mock_status, quantity, mock_avg_price
        )
        return

    # 4. Live Execution Mode
    # Deferred imports to ensure third-party errors are caught at runtime
    from binance.exceptions import BinanceAPIException, BinanceOrderException

    # Initializing Client Wrapper
    try:
        client_wrapper = BinanceFuturesClient()
    except BinanceClientError as bce:
        handle_error("Binance Client Error", str(bce), str(bce))

    # Placing order
    try:
        if order_type == "MARKET":
            response = place_market_order(
                client=client_wrapper,
                symbol=symbol,
                side=side,
                quantity=quantity
            )
        else:
            response = place_limit_order(
                client=client_wrapper,
                symbol=symbol,
                side=side,
                quantity=quantity,
                price=price  # Note: Validator guarantees price is not None here
            )

        # 5. After Placement: Print Response Details to Terminal
        print("=== ORDER RESPONSE ===")
        print(f"Order ID: {response.order_id}")
        print(f"Status: {response.status}")
        print(f"Executed Quantity: {response.executed_qty}")
        print(f"Average Price: {response.avg_price if response.avg_price is not None else 'N/A'}")
        print()
        print("Order placed successfully")

        # Log order response details
        logger.info(
            "Order placed successfully - ID: %s, Status: %s, Executed Qty: %s, Avg Price: %s",
            response.order_id, response.status, response.executed_qty, response.avg_price
        )

    except BinanceAPIException as bae:
        detail = f"code={bae.code}, message={bae.message}, status={bae.status_code}"
        handle_error("Binance API Error", bae.message, detail)
    except BinanceOrderException as boe:
        handle_error("Binance Order Error", boe.message, boe.message)
    except requests.exceptions.RequestException as re:
        handle_error(
            "Network Error",
            "Failed to communicate with Binance Futures Testnet. Please check network connection.",
            str(re)
        )
    except Exception as e:
        # Logs unexpected exceptions with full stack trace in the file trading.log
        logger.exception("Unexpected exception occurred during order execution")
        # Print a generic clean error message to terminal
        print(f"Error: An unexpected error occurred: {e}", file=sys.stderr)
        print("Final order status: FAILED", file=sys.stderr)
        sys.exit(1)

if __name__ == "__main__":
    main()
