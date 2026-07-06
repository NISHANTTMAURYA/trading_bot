import logging
import time
from binance.client import Client as BinanceLibraryClient
from binance.exceptions import BinanceAPIException

logger = logging.getLogger("trading_bot")

class BinanceClientError(Exception):
    """Base exception for Binance client errors."""
    pass

class BinanceAPIError(BinanceClientError):
    """Exception raised when Binance API returns an error response."""
    def __init__(self, code: int, message: str, response_data: dict = None):
        self.code = code
        self.message = message
        self.response_data = response_data
        super().__init__(f"Binance API Error {code}: {message}")

class BinanceFuturesClient:
    """
    Binance Futures Testnet client wrapper using python-binance library.
    """
    def __init__(
        self,
        api_key: str,
        api_secret: str,
        base_url: str = "https://testnet.binancefuture.com"
    ):
        if not api_key or not api_secret:
            raise BinanceClientError("API Key and Secret must be provided.")
        
        try:
            # Initialize the python-binance client
            # Pass timeout parameters via requests_params
            self.lib_client = BinanceLibraryClient(
                api_key=api_key,
                api_secret=api_secret,
                requests_params={"timeout": 15}
            )
            
            # Point the library client to the Binance Futures Testnet URL
            # Note: python-binance futures methods use FUTURES_URL (which defaults to production /fapi)
            # We override FUTURES_URL. The URL should end with '/fapi'
            self.lib_client.FUTURES_URL = f"{base_url.rstrip('/')}/fapi"
            
            # Synchronize library timestamp offset
            self.sync_time()
            
        except Exception as e:
            logger.error(f"Failed to initialize Binance Client: {e}")
            raise BinanceClientError(f"Initialization failure: {e}")

    def sync_time(self):
        """
        Synchronizes client timestamp offset with Binance server time
        to prevent timestamp errors (-1021 INVALID_TIMESTAMP).
        """
        try:
            logger.debug("Requesting server time to synchronize clock...")
            start_ms = int(time.time() * 1000)
            res = self.lib_client.futures_ping() # Ping futures endpoint first
            
            # Fetch server time
            server_time_res = self.lib_client.get_server_time()
            server_time_ms = server_time_res["serverTime"]
            end_ms = int(time.time() * 1000)
            
            latency = (end_ms - start_ms) // 2
            offset = server_time_ms - start_ms - latency
            
            # Set the timestamp offset on the library client
            self.lib_client.timestamp_offset = offset
            logger.info(f"Time synced. Library offset: {offset} ms. Est. latency: {latency} ms.")
        except Exception as e:
            logger.warning(f"Failed to sync server time, defaulting offset to 0. Error: {e}")
            self.lib_client.timestamp_offset = 0

    def create_order(self, **params) -> dict:
        """
        Submits a standard order (MARKET, LIMIT) using python-binance.
        """
        logger.info(f"API REQUEST | Placing standard order | Params: {params}")
        try:
            response = self.lib_client.futures_create_order(**params)
            logger.info("API RESPONSE | Status: 200 (Success)")
            logger.debug(f"API RESPONSE PAYLOAD: {response}")
            return response
        except BinanceAPIException as api_err:
            logger.error(f"Binance API error response: code={api_err.code}, msg={api_err.message}")
            raise BinanceAPIError(api_err.code, api_err.message, {"code": api_err.code, "msg": api_err.message})
        except Exception as e:
            logger.error(f"Network error during API call: {e}")
            raise BinanceClientError(f"Network / connection failure: {e}")

    def create_algo_order(self, **params) -> dict:
        """
        Submits a conditional algo order (STOP_MARKET, STOP_LIMIT) using python-binance.
        """
        logger.info(f"API REQUEST | Placing algo order | Params: {params}")
        try:
            response = self.lib_client.futures_create_algo_order(**params)
            logger.info("API RESPONSE | Status: 200 (Success)")
            logger.debug(f"API RESPONSE PAYLOAD: {response}")
            return response
        except BinanceAPIException as api_err:
            logger.error(f"Binance API error response: code={api_err.code}, msg={api_err.message}")
            raise BinanceAPIError(api_err.code, api_err.message, {"code": api_err.code, "msg": api_err.message})
        except Exception as e:
            logger.error(f"Network error during API call: {e}")
            raise BinanceClientError(f"Network / connection failure: {e}")
