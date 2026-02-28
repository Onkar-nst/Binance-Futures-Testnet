"""
Input validators for trading bot parameters.
All validators raise ValueError with a descriptive message on failure.
"""

from typing import Optional

# Supported values
VALID_SIDES = ("BUY", "SELL")
VALID_ORDER_TYPES = ("MARKET", "LIMIT", "STOP_LIMIT")


def validate_symbol(symbol: str) -> str:
    """Validate and normalise the trading symbol (e.g. BTCUSDT)."""
    if not symbol or not symbol.strip():
        raise ValueError("Symbol cannot be empty.")
    symbol = symbol.strip().upper()
    if not symbol.isalpha():
        raise ValueError(f"Symbol must contain only letters, got: '{symbol}'")
    if len(symbol) < 2:
        raise ValueError(f"Symbol too short: '{symbol}'")
    return symbol


def validate_side(side: str) -> str:
    """Validate the order side (BUY or SELL)."""
    if not side:
        raise ValueError("Side cannot be empty.")
    side = side.strip().upper()
    if side not in VALID_SIDES:
        raise ValueError(f"Invalid side '{side}'. Must be one of: {', '.join(VALID_SIDES)}")
    return side


def validate_order_type(order_type: str) -> str:
    """Validate the order type (MARKET, LIMIT, or STOP_LIMIT)."""
    if not order_type:
        raise ValueError("Order type cannot be empty.")
    order_type = order_type.strip().upper()
    if order_type not in VALID_ORDER_TYPES:
        raise ValueError(
            f"Invalid order type '{order_type}'. Must be one of: {', '.join(VALID_ORDER_TYPES)}"
        )
    return order_type


def validate_quantity(quantity: str | float) -> float:
    """Validate the order quantity (must be a positive number)."""
    try:
        qty = float(quantity)
    except (TypeError, ValueError):
        raise ValueError(f"Quantity must be a valid number, got: '{quantity}'")
    if qty <= 0:
        raise ValueError(f"Quantity must be positive, got: {qty}")
    return qty


def validate_price(price: Optional[str | float], order_type: str) -> Optional[float]:
    """
    Validate the price parameter.
    Required for LIMIT and STOP_LIMIT orders; ignored for MARKET.
    """
    if order_type == "MARKET":
        return None

    if price is None:
        raise ValueError(f"Price is required for {order_type} orders.")
    try:
        p = float(price)
    except (TypeError, ValueError):
        raise ValueError(f"Price must be a valid number, got: '{price}'")
    if p <= 0:
        raise ValueError(f"Price must be positive, got: {p}")
    return p


def validate_stop_price(stop_price: Optional[str | float], order_type: str) -> Optional[float]:
    """
    Validate the stop price parameter.
    Required only for STOP_LIMIT orders.
    """
    if order_type != "STOP_LIMIT":
        return None

    if stop_price is None:
        raise ValueError("Stop price is required for STOP_LIMIT orders.")
    try:
        sp = float(stop_price)
    except (TypeError, ValueError):
        raise ValueError(f"Stop price must be a valid number, got: '{stop_price}'")
    if sp <= 0:
        raise ValueError(f"Stop price must be positive, got: {sp}")
    return sp


def validate_order_params(
    symbol: str,
    side: str,
    order_type: str,
    quantity: str | float,
    price: Optional[str | float] = None,
    stop_price: Optional[str | float] = None,
) -> dict:
    """
    Validate all order parameters at once.

    Returns:
        dict with validated and normalised parameter values.

    Raises:
        ValueError if any parameter is invalid.
    """
    validated_type = validate_order_type(order_type)
    return {
        "symbol": validate_symbol(symbol),
        "side": validate_side(side),
        "order_type": validated_type,
        "quantity": validate_quantity(quantity),
        "price": validate_price(price, validated_type),
        "stop_price": validate_stop_price(stop_price, validated_type),
    }
