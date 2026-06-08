from dataclasses import dataclass
from typing import Any
from bot.client import BinanceFuturesClient

@dataclass
class OrderResponse:
    """
    Structured order placement response.
    """
    order_id: int | str
    status: str
    executed_qty: float
    avg_price: float | None
    raw_response: dict[str, Any]

def place_market_order(
    client: BinanceFuturesClient,
    symbol: str,
    side: str,
    quantity: float
) -> OrderResponse:
    """
    Places a MARKET order on Binance Futures Testnet.

    Args:
        client: The initialized BinanceFuturesClient wrapper.
        symbol: The trading pair symbol (e.g. 'BTCUSDT').
        side: 'BUY' or 'SELL'.
        quantity: The quantity to trade.

    Returns:
        OrderResponse: Structured response details.
    """
    raw_client = client.get_raw_client()
    
    # Place futures market order with 60s recvWindow to tolerate local clock drift
    response = raw_client.futures_create_order(
        symbol=symbol,
        side=side,
        type="MARKET",
        quantity=quantity,
        recvWindow=60000
    )
    
    # Parse executed quantity and average price
    executed_qty = float(response.get("executedQty", 0.0))
    avg_price_str = response.get("avgPrice")
    avg_price = float(avg_price_str) if avg_price_str else None
    
    # If avg_price is 0.0, let's treat it as None or 0.0 depending on fills
    if avg_price == 0.0:
        avg_price = None

    return OrderResponse(
        order_id=response.get("orderId", "N/A"),
        status=response.get("status", "UNKNOWN"),
        executed_qty=executed_qty,
        avg_price=avg_price,
        raw_response=response
    )

def place_limit_order(
    client: BinanceFuturesClient,
    symbol: str,
    side: str,
    quantity: float,
    price: float
) -> OrderResponse:
    """
    Places a LIMIT order on Binance Futures Testnet.

    Args:
        client: The initialized BinanceFuturesClient wrapper.
        symbol: The trading pair symbol (e.g. 'BTCUSDT').
        side: 'BUY' or 'SELL'.
        quantity: The quantity to trade.
        price: The limit price.

    Returns:
        OrderResponse: Structured response details.
    """
    raw_client = client.get_raw_client()
    
    # Place futures limit order with 60s recvWindow to tolerate local clock drift.
    # Note: LIMIT orders require timeInForce. We use GTC (Good 'Til Cancelled).
    response = raw_client.futures_create_order(
        symbol=symbol,
        side=side,
        type="LIMIT",
        quantity=quantity,
        price=price,
        timeInForce="GTC",
        recvWindow=60000
    )
    
    # Parse executed quantity and average price
    executed_qty = float(response.get("executedQty", 0.0))
    avg_price_str = response.get("avgPrice")
    avg_price = float(avg_price_str) if avg_price_str else None
    
    if avg_price == 0.0:
        avg_price = None

    return OrderResponse(
        order_id=response.get("orderId", "N/A"),
        status=response.get("status", "UNKNOWN"),
        executed_qty=executed_qty,
        avg_price=avg_price,
        raw_response=response
    )
