import re

VALID_SIDES = {"BUY", "SELL"}
VALID_TYPES = {"MARKET", "LIMIT", "STOP_MARKET", "STOP_LIMIT"}

def validate_symbol(symbol: str) -> str:
    """Validates and returns normalized symbol (e.g. BTCUSDT)"""
    if not symbol:
        raise ValueError("Symbol cannot be empty.")
    
    symbol_clean = symbol.strip().upper()
    # Binance symbols are typically alphanumeric, e.g. BTCUSDT, ETHUSDT, 1000LUNCUSDT
    if not re.match(r"^[A-Z0-9]{3,20}$", symbol_clean):
        raise ValueError(f"Invalid symbol format: '{symbol}'. Must be alphanumeric and 3-20 chars (e.g., BTCUSDT).")
    
    return symbol_clean

def validate_side(side: str) -> str:
    """Validates and returns normalized order side (BUY/SELL)"""
    if not side:
        raise ValueError("Side cannot be empty.")
    
    side_clean = side.strip().upper()
    if side_clean not in VALID_SIDES:
        raise ValueError(f"Invalid side: '{side}'. Must be one of {VALID_SIDES}.")
    
    return side_clean

def validate_order_type(order_type: str) -> str:
    """Validates and returns normalized order type"""
    if not order_type:
        raise ValueError("Order type cannot be empty.")
    
    type_clean = order_type.strip().upper()
    if type_clean not in VALID_TYPES:
        raise ValueError(f"Invalid order type: '{order_type}'. Must be one of {VALID_TYPES}.")
    
    return type_clean

def validate_positive_number(val, name: str) -> float:
    """Validates that a value is a valid positive float"""
    if val is None:
        raise ValueError(f"'{name}' is required but not provided.")
    try:
        num = float(val)
    except (ValueError, TypeError):
        raise ValueError(f"Invalid '{name}': '{val}'. Must be a valid number.")
    
    if num <= 0:
        raise ValueError(f"'{name}' must be greater than zero. Got {num}.")
    
    return num

def validate_order_inputs(
    symbol: str,
    side: str,
    order_type: str,
    quantity: str,
    price: str = None,
    stop_price: str = None
) -> dict:
    """
    Validates all inputs for placing an order.
    Returns a dictionary of cleaned/validated inputs.
    Raises ValueError on validation failures.
    """
    cleaned_symbol = validate_symbol(symbol)
    cleaned_side = validate_side(side)
    cleaned_type = validate_order_type(order_type)
    cleaned_qty = validate_positive_number(quantity, "quantity")
    
    cleaned_price = None
    cleaned_stop_price = None

    # Check dependencies based on order type
    if cleaned_type in {"LIMIT", "STOP_LIMIT"}:
        cleaned_price = validate_positive_number(price, "price")
        
    if cleaned_type in {"STOP_MARKET", "STOP_LIMIT"}:
        cleaned_stop_price = validate_positive_number(stop_price, "stop_price")

    return {
        "symbol": cleaned_symbol,
        "side": cleaned_side,
        "type": cleaned_type,
        "quantity": cleaned_qty,
        "price": cleaned_price,
        "stop_price": cleaned_stop_price
    }
