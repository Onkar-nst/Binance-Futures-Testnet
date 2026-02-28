"""
Order placement logic and response formatting.
Acts as the business-logic layer between the CLI and the API client.
"""

import logging
from typing import Any

from bot.client import BinanceClient
from bot.validators import validate_order_params

logger = logging.getLogger("trading_bot.orders")


# ──────────────────────────────────────────────────────────────
# Order placement functions
# ──────────────────────────────────────────────────────────────
def place_market_order(client: BinanceClient, symbol: str, side: str, quantity: float) -> dict:
    """Place a MARKET order."""
    params = validate_order_params(symbol, side, "MARKET", quantity)
    return client.place_order(
        symbol=params["symbol"],
        side=params["side"],
        order_type="MARKET",
        quantity=params["quantity"],
    )


def place_limit_order(
    client: BinanceClient, symbol: str, side: str, quantity: float, price: float
) -> dict:
    """Place a LIMIT order."""
    params = validate_order_params(symbol, side, "LIMIT", quantity, price=price)
    return client.place_order(
        symbol=params["symbol"],
        side=params["side"],
        order_type="LIMIT",
        quantity=params["quantity"],
        price=params["price"],
    )


def place_stop_limit_order(
    client: BinanceClient,
    symbol: str,
    side: str,
    quantity: float,
    price: float,
    stop_price: float,
) -> dict:
    """Place a STOP_LIMIT order (bonus feature)."""
    params = validate_order_params(
        symbol, side, "STOP_LIMIT", quantity, price=price, stop_price=stop_price
    )
    return client.place_order(
        symbol=params["symbol"],
        side=params["side"],
        order_type="STOP_LIMIT",
        quantity=params["quantity"],
        price=params["price"],
        stop_price=params["stop_price"],
    )


# ──────────────────────────────────────────────────────────────
# Unified order dispatcher
# ──────────────────────────────────────────────────────────────
def place_order(
    client: BinanceClient,
    symbol: str,
    side: str,
    order_type: str,
    quantity: float,
    price: float = None,
    stop_price: float = None,
) -> dict:
    """
    Dispatch to the correct order function based on order_type.

    Returns:
        Raw API response dict.
    """
    if order_type == "MARKET":
        return place_market_order(client, symbol, side, quantity)
    elif order_type == "LIMIT":
        return place_limit_order(client, symbol, side, quantity, price)
    elif order_type == "STOP_LIMIT":
        return place_stop_limit_order(client, symbol, side, quantity, price, stop_price)
    else:
        raise ValueError(f"Unsupported order type: {order_type}")


# ──────────────────────────────────────────────────────────────
# Response formatting
# ──────────────────────────────────────────────────────────────
def format_order_request(
    symbol: str, side: str, order_type: str, quantity: float,
    price: float = None, stop_price: float = None,
) -> str:
    """Build a human-readable order request summary."""
    lines = [
        "┌─────────────────────────────────────────┐",
        "│          ORDER REQUEST SUMMARY           │",
        "├─────────────────────────────────────────┤",
        f"│  Symbol     :  {symbol:<24} │",
        f"│  Side       :  {side:<24} │",
        f"│  Type       :  {order_type:<24} │",
        f"│  Quantity   :  {str(quantity):<24} │",
    ]
    if price is not None:
        lines.append(f"│  Price      :  {str(price):<24} │")
    if stop_price is not None:
        lines.append(f"│  Stop Price :  {str(stop_price):<24} │")
    lines.append("└─────────────────────────────────────────┘")
    return "\n".join(lines)


def format_order_response(response: dict[str, Any]) -> str:
    """Build a human-readable order response summary."""
    order_id = response.get("orderId", "N/A")
    status = response.get("status", "N/A")
    executed_qty = response.get("executedQty", "N/A")
    avg_price = response.get("avgPrice", "N/A")
    order_type = response.get("type", "N/A")
    side = response.get("side", "N/A")
    symbol = response.get("symbol", "N/A")
    orig_qty = response.get("origQty", "N/A")
    price = response.get("price", "N/A")
    time_in_force = response.get("timeInForce", "N/A")
    update_time = response.get("updateTime", "N/A")

    lines = [
        "┌─────────────────────────────────────────┐",
        "│         ORDER RESPONSE DETAILS           │",
        "├─────────────────────────────────────────┤",
        f"│  Order ID   :  {str(order_id):<24} │",
        f"│  Symbol     :  {str(symbol):<24} │",
        f"│  Side       :  {str(side):<24} │",
        f"│  Type       :  {str(order_type):<24} │",
        f"│  Status     :  {str(status):<24} │",
        f"│  Orig Qty   :  {str(orig_qty):<24} │",
        f"│  Exec Qty   :  {str(executed_qty):<24} │",
        f"│  Price      :  {str(price):<24} │",
        f"│  Avg Price  :  {str(avg_price):<24} │",
        f"│  TIF        :  {str(time_in_force):<24} │",
        f"│  Updated    :  {str(update_time):<24} │",
        "└─────────────────────────────────────────┘",
    ]
    return "\n".join(lines)
