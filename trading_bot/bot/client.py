"""Binance Futures API client wrapper."""

import requests
import hmac
import hashlib
import time
from typing import Dict, Any, Optional
from urllib.parse import urlencode
from .logging_config import logger


class BinanceClientException(Exception):
    """Custom exception for Binance client errors."""
    pass


class BinanceClient:
    """Wrapper for Binance Futures Testnet API."""
    
    # Testnet URL
    TESTNET_BASE_URL = "https://testnet.binancefuture.com"
    
    # API endpoints
    ENDPOINTS = {
        "order": "/fapi/v1/order",
        "account": "/fapi/v2/account",
        "exchangeInfo": "/fapi/v1/exchangeInfo",
    }
    
    def __init__(self, api_key: str, api_secret: str):
        """
        Initialize Binance Futures client.
        
        Args:
            api_key: Binance API key
            api_secret: Binance API secret
            
        Raises:
            BinanceClientException: If credentials are invalid
        """
        if not api_key or not api_secret:
            raise BinanceClientException("API key and secret are required")
        
        self.api_key = api_key.strip()
        self.api_secret = api_secret.strip()
        self.base_url = self.TESTNET_BASE_URL
        # Time offset (server_time - local_time) in milliseconds
        self.time_offset_ms = 0

        # Attempt to sync time with Binance server to avoid timestamp issues
        try:
            self._sync_time()
        except Exception:
            # Non-fatal; we'll attempt to sync again on demand
            logger.warning("Initial time sync failed; will retry on demand")
        
        logger.info("BinanceClient initialized with testnet")
    
    def _generate_signature(self, query_string: str) -> str:
        """
        Generate HMAC SHA256 signature for API request.
        
        Args:
            query_string: Query string to sign
            
        Returns:
            Signature hash
        """
        return hmac.new(
            self.api_secret.encode(),
            query_string.encode(),
            hashlib.sha256
        ).hexdigest()
    
    def _get_headers(self) -> Dict[str, str]:
        """Get request headers with API key."""
        return {
            "X-MBX-APIKEY": self.api_key,
            "Content-Type": "application/x-www-form-urlencoded"
        }

    def _sync_time(self) -> None:
        """Sync local clock with Binance server time.

        Stores the offset (server_time - local_time) in milliseconds to adjust
        future signed requests' timestamps. Non-fatal; logs warnings on failure.
        """
        url = f"{self.base_url}/fapi/v1/time"
        try:
            resp = requests.get(url, timeout=5)
            if resp.status_code == 200:
                data = resp.json()
                server_time = int(data.get("serverTime", 0))
                local_time = int(time.time() * 1000)
                self.time_offset_ms = server_time - local_time
                logger.info(f"Time synced: offset={self.time_offset_ms} ms")
            else:
                logger.warning(f"Time sync failed, status={resp.status_code}")
        except Exception as e:
            logger.warning(f"Time sync error: {e}")

    def _current_timestamp(self) -> int:
        """Return current timestamp adjusted by last known server offset."""
        return int(time.time() * 1000 + self.time_offset_ms)
    
    def _make_request(
        self,
        method: str,
        endpoint: str,
        params: Dict[str, Any],
        signed: bool = True
    ) -> Dict[str, Any]:
        """
        Make HTTP request to Binance API.
        
        Args:
            method: HTTP method (GET, POST, DELETE)
            endpoint: API endpoint path
            params: Request parameters
            signed: Whether to sign the request
            
        Returns:
            Response JSON
            
        Raises:
            BinanceClientException: If request fails
        """
        url = f"{self.base_url}{endpoint}"
        
        # We'll build a local copy of params to avoid mutating the caller's dict
        params_to_send = params.copy()

        attempts = 0
        max_attempts = 2 if signed else 1
        while attempts < max_attempts:
            if signed:
                # Ensure timestamp is adjusted for server offset
                params_to_send["timestamp"] = self._current_timestamp()
                query_string = urlencode(params_to_send)
                params_to_send["signature"] = self._generate_signature(query_string)
            else:
                # Unsigned requests use the params as-is
                params_to_send = params.copy()
        
            headers = self._get_headers()
            
            try:
                logger.debug(f"Making {method} request to {endpoint} with params: {params_to_send}")
                
                if method == "GET":
                    response = requests.get(url, params=params_to_send, headers=headers, timeout=10)
                elif method == "POST":
                    response = requests.post(url, data=params_to_send, headers=headers, timeout=10)
                elif method == "DELETE":
                    response = requests.delete(url, data=params_to_send, headers=headers, timeout=10)
                else:
                    raise BinanceClientException(f"Unsupported HTTP method: {method}")
                
                # Log response
                logger.debug(f"Response status: {response.status_code}")
                
                # Check for HTTP errors
                if response.status_code != 200:
                    error_data = response.text
                    try:
                        error_data = response.json()
                    except:
                        pass

                    error_msg = f"HTTP {response.status_code}: {error_data}"
                    logger.error(error_msg)

                    # Handle timestamp skew error specifically (-1021)
                    try:
                        if isinstance(error_data, dict) and error_data.get("code") == -1021 and signed and attempts == 0:
                            logger.warning("Timestamp outside recvWindow; syncing time and retrying once")
                            # Attempt to resync time and retry once
                            try:
                                self._sync_time()
                            except Exception:
                                logger.warning("Time sync retry failed")
                            # prepare for next attempt by rebuilding params_to_send
                            params_to_send = params.copy()
                            attempts += 1
                            continue
                    except Exception:
                        pass

                    raise BinanceClientException(error_msg)
                
                result = response.json()
                logger.debug(f"Response data: {result}")
                
                return result
                
            except requests.exceptions.Timeout:
                error_msg = "Request timeout - API is not responding"
                logger.error(error_msg)
                raise BinanceClientException(error_msg)
            
            except requests.exceptions.ConnectionError:
                error_msg = "Connection error - unable to reach Binance API"
                logger.error(error_msg)
                raise BinanceClientException(error_msg)
            
            except requests.exceptions.RequestException as e:
                error_msg = f"Request failed: {str(e)}"
                logger.error(error_msg)
                raise BinanceClientException(error_msg)
    
    def place_order(
        self,
        symbol: str,
        side: str,
        order_type: str,
        quantity: float,
        price: Optional[float] = None,
        stop_price: Optional[float] = None
    ) -> Dict[str, Any]:
        """
        Place an order on Binance Futures Testnet.
        
        Args:
            symbol: Trading symbol (e.g., BTCUSDT)
            side: Order side (BUY or SELL)
            order_type: Order type (MARKET, LIMIT, or STOP_LIMIT)
            quantity: Order quantity
            price: Price (required for LIMIT and STOP_LIMIT)
            stop_price: Stop price (required for STOP_LIMIT)
            
        Returns:
            Order response from API
            
        Raises:
            BinanceClientException: If order placement fails
        """
        params = {
            "symbol": symbol.upper(),
            "side": side.upper(),
            "type": order_type.upper(),
            "quantity": quantity,
        }
        
        # Add price for limit orders
        if order_type.upper() in ["LIMIT", "STOP_LIMIT"]:
            params["price"] = price
            params["timeInForce"] = "GTC"  # Good-Til-Canceled
        
        # Add stop price for stop-limit orders
        if order_type.upper() == "STOP_LIMIT":
            params["stopPrice"] = stop_price
        
        logger.info(f"Placing {order_type} order: {symbol} {side} {quantity}")
        
        try:
            response = self._make_request("POST", self.ENDPOINTS["order"], params, signed=True)
            
            logger.info(f"Order placed successfully - Order ID: {response.get('orderId')}")
            
            return response
            
        except BinanceClientException as e:
            logger.error(f"Order placement failed: {str(e)}")
            raise
    
    def get_account_info(self) -> Dict[str, Any]:
        """
        Get account information.
        
        Returns:
            Account information
            
        Raises:
            BinanceClientException: If request fails
        """
        logger.info("Fetching account information")
        
        try:
            response = self._make_request("GET", self.ENDPOINTS["account"], {}, signed=True)
            return response
        except BinanceClientException as e:
            logger.error(f"Failed to fetch account info: {str(e)}")
            raise
    
    def get_symbol_info(self, symbol: str) -> Optional[Dict[str, Any]]:
        """
        Get symbol trading information.
        
        Args:
            symbol: Trading symbol
            
        Returns:
            Symbol info or None if not found
        """
        logger.debug(f"Fetching symbol info for {symbol}")
        
        try:
            response = self._make_request("GET", self.ENDPOINTS["exchangeInfo"], {}, signed=False)
            
            symbols = response.get("symbols", [])
            for sym_info in symbols:
                if sym_info.get("symbol") == symbol.upper():
                    return sym_info
            
            logger.warning(f"Symbol {symbol} not found in exchange info")
            return None
            
        except BinanceClientException as e:
            logger.error(f"Failed to fetch symbol info: {str(e)}")
            return None
