import argparse
import os
import sys

# Append parent directory to sys.path so we can import from trading_bot package
sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))

from trading_bot.bot.logging_config import setup_logging
from trading_bot.bot.validators import validate_order_inputs
from trading_bot.bot.client import BinanceFuturesClient, BinanceClientError, BinanceAPIError
from trading_bot.bot.orders import place_futures_order, parse_order_response

def load_dotenv(filepath: str = ".env"):
    """
    Dynamically loads environment variables from a .env file.
    Does not overwrite existing environment variables.
    """
    if not os.path.exists(filepath):
        return
    try:
        with open(filepath, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if not line or line.startswith("#"):
                    continue
                if "=" in line:
                    key, val = line.split("=", 1)
                    key = key.strip()
                    val = val.strip().strip('"').strip("'")
                    if key and key not in os.environ:
                        os.environ[key] = val
    except Exception as e:
        print(f"Warning: Failed to load .env file: {e}", file=sys.stderr)

def main():
    parser = argparse.ArgumentParser(
        description="Binance Futures Testnet Trading Bot CLI - Place market and limit orders.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter
    )
    
    # Core Order Parameters
    parser.add_argument("--symbol", required=True, help="Trading symbol (e.g., BTCUSDT)")
    parser.add_argument("--side", required=True, choices=["BUY", "SELL", "buy", "sell"], help="Order side")
    parser.add_argument(
        "--type", 
        required=True, 
        choices=["MARKET", "LIMIT", "STOP_MARKET", "STOP_LIMIT", "market", "limit", "stop_market", "stop_limit"], 
        help="Order type"
    )
    parser.add_argument("--quantity", required=True, help="Quantity to trade")
    parser.add_argument("--price", help="Limit price (required for LIMIT & STOP_LIMIT)")
    parser.add_argument("--stop-price", help="Trigger price (required for STOP_MARKET & STOP_LIMIT)")
    
    # Configurations
    parser.add_argument("--env-file", default=".env", help="Path to .env file for loading API keys")
    parser.add_argument("--log-file", default="bot.log", help="Path to the log file")
    
    args = parser.parse_args()
    
    # 1. Initialize logging
    logger = setup_logging(args.log_file)
    logger.info("Starting Trading Bot CLI run...")
    
    # 2. Load .env credentials
    load_dotenv(args.env_file)
    
    # 3. Retrieve credentials
    api_key = os.environ.get("BINANCE_API_KEY")
    api_secret = os.environ.get("BINANCE_API_SECRET")
    
    if not api_key or not api_secret:
        print("Error: API credentials are missing.", file=sys.stderr)
        print("Please set BINANCE_API_KEY and BINANCE_API_SECRET in your environment or a .env file.", file=sys.stderr)
        logger.error("API Key or API Secret missing from environment configurations.")
        sys.exit(1)
        
    # 4. Input Validation
    try:
        validated = validate_order_inputs(
            symbol=args.symbol,
            side=args.side,
            order_type=args.type,
            quantity=args.quantity,
            price=args.price,
            stop_price=args.stop_price
        )
    except ValueError as val_err:
        print(f"Validation Error: {val_err}", file=sys.stderr)
        logger.error(f"Input validation failed: {val_err}")
        sys.exit(1)
        
    # 5. Print Order Request Summary
    print("\n" + "="*50)
    print("              ORDER REQUEST SUMMARY")
    print("="*50)
    print(f"Symbol      : {validated['symbol']}")
    print(f"Side        : {validated['side']}")
    print(f"Order Type  : {validated['type']}")
    print(f"Quantity    : {validated['quantity']}")
    print(f"Price       : {validated['price'] if validated['price'] is not None else 'N/A'}")
    print(f"Stop Price  : {validated['stop_price'] if validated['stop_price'] is not None else 'N/A'}")
    print("="*50)
    
    # 6. Initialize Client & Send Request
    try:
        print("\nInitializing Binance Futures Client...")
        client = BinanceFuturesClient(api_key=api_key, api_secret=api_secret)
        
        print("Submitting order to Binance Futures Testnet...")
        raw_response = place_futures_order(
            client=client,
            symbol=validated["symbol"],
            side=validated["side"],
            order_type=validated["type"],
            quantity=validated["quantity"],
            price=validated["price"],
            stop_price=validated["stop_price"]
        )
        
        parsed = parse_order_response(raw_response)
        
        # 7. Print Order Response Details
        print("\n" + "="*50)
        print("            ORDER PLACEMENT SUCCESS")
        print("="*50)
        print(f"Order ID     : {parsed['orderId']}")
        print(f"Client Ord ID: {parsed['clientOrderId']}")
        print(f"Symbol       : {parsed['symbol']}")
        print(f"Side         : {parsed['side']}")
        print(f"Type         : {parsed['type']}")
        print(f"Status       : {parsed['status']}")
        print(f"Executed Qty : {parsed['executedQty']}")
        print(f"Avg Price    : {parsed['avgPrice']}")
        print("="*50)
        print("\nSuccess: Order placed successfully on Testnet!\n")
        logger.info(f"Order placed successfully: {parsed}")
        
    except BinanceAPIError as api_err:
        print("\n" + "="*50, file=sys.stderr)
        print("             BINANCE API ERROR", file=sys.stderr)
        print("="*50, file=sys.stderr)
        print(f"Error Code   : {api_err.code}", file=sys.stderr)
        print(f"Message      : {api_err.message}", file=sys.stderr)
        print("="*50, file=sys.stderr)
        print("\nFailure: Order placement rejected by Binance.\n", file=sys.stderr)
        sys.exit(1)
        
    except BinanceClientError as cli_err:
        print(f"\nClient Error: {cli_err}", file=sys.stderr)
        sys.exit(1)
        
    except Exception as general_err:
        print(f"\nUnexpected Error: {general_err}", file=sys.stderr)
        logger.exception("An unexpected error occurred during execution.")
        sys.exit(1)

if __name__ == "__main__":
    main()
