import logging
from .client import BinanceFuturesClient

logger = logging.getLogger("trading_bot")

def place_futures_order(
    client: BinanceFuturesClient,
    symbol: str,
    side: str,
    order_type: str,
    quantity: float,
    price: float = None,
    stop_price: float = None
) -> dict:
    """
    Prepares and places an order on Binance Futures Testnet.
    Uses /fapi/v1/order for MARKET/LIMIT, and /fapi/v1/algoOrder for STOP_MARKET/STOP_LIMIT.
    
    Parameters:
    - client: BinanceFuturesClient instance
    - symbol: e.g., 'BTCUSDT'
    - side: 'BUY' or 'SELL'
    - order_type: 'MARKET', 'LIMIT', 'STOP_MARKET', or 'STOP_LIMIT'
    - quantity: Order quantity as float
    - price: Order price (required for LIMIT, STOP_LIMIT)
    - stop_price: Stop price (required for STOP_MARKET, STOP_LIMIT)
    
    Returns:
    - Dict response from Binance API
    """
    # Route to appropriate endpoint based on order type
    if order_type in {"STOP_MARKET", "STOP_LIMIT"}:
        endpoint = "/fapi/v1/algoOrder"
        
        # Mapping to Binance Algo API types
        algo_type_map = {
            "STOP_MARKET": "STOP_MARKET",
            "STOP_LIMIT": "STOP" # Binance Algo API calls Stop Limit orders 'STOP'
        }
        
        params = {
            "algoType": "CONDITIONAL",
            "symbol": symbol,
            "side": side,
            "type": algo_type_map[order_type],
            "quantity": str(quantity),
            "triggerPrice": str(stop_price),
            "workingType": "CONTRACT_PRICE"
        }
        
        if order_type == "STOP_LIMIT":
            params["price"] = str(price)
            params["timeInForce"] = "GTC"
    else:
        endpoint = "/fapi/v1/order"
        params = {
            "symbol": symbol,
            "side": side,
            "type": order_type,
            "quantity": str(quantity),
            "newOrderRespType": "RESULT"
        }
        
        if order_type == "LIMIT":
            params["price"] = str(price)
            params["timeInForce"] = "GTC"

    logger.debug(f"Prepared order params: {params}")
    
    try:
        if order_type in {"STOP_MARKET", "STOP_LIMIT"}:
            response = client.create_algo_order(**params)
        else:
            response = client.create_order(**params)
        return response
    except Exception as e:
        logger.error(f"Failed to place order: {e}")
        raise

def parse_order_response(response: dict) -> dict:
    """
    Extracts key fields from standard or algo Binance order responses.
    """
    is_algo = "algoId" in response
    
    if is_algo:
        return {
            "symbol": response.get("symbol"),
            "orderId": response.get("algoId"),
            "clientOrderId": response.get("clientAlgoId"),
            "side": response.get("side"),
            "type": response.get("orderType"),
            "status": response.get("algoStatus") or "NEW",
            "executedQty": "0.00 (Trigger Order)",
            "origQty": response.get("quantity"),
            "avgPrice": response.get("price") or "N/A",
            "stopPrice": response.get("triggerPrice")
        }
    else:
        return {
            "symbol": response.get("symbol"),
            "orderId": response.get("orderId"),
            "clientOrderId": response.get("clientOrderId"),
            "side": response.get("side"),
            "type": response.get("type"),
            "status": response.get("status"),
            "executedQty": response.get("executedQty"),
            "origQty": response.get("origQty"),
            "avgPrice": response.get("avgPrice") or response.get("price") or "N/A",
            "stopPrice": "N/A"
        }

