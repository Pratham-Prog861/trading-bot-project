import os
from dotenv import load_dotenv
from binance import Client

class BinanceClientError(Exception):
    """Custom exception for Binance client errors."""
    pass

class BinanceFuturesClient:
    """
    Wrapper for the Binance Client configured for Futures Testnet.
    Isolates Binance client initialization and credentials loading.
    """
    def __init__(self) -> None:
        # Load environment variables from .env
        load_dotenv()
        
        self.api_key = os.getenv("BINANCE_API_KEY")
        self.api_secret = os.getenv("BINANCE_SECRET_KEY")
        
        if not self.api_key or not self.api_secret:
            raise BinanceClientError(
                "Missing Binance API credentials. "
                "Ensure BINANCE_API_KEY and BINANCE_SECRET_KEY are set in your environment or .env file."
            )
        
        try:
            # testnet=True sets the base URLs to the testnet endpoints
            self.client = Client(self.api_key, self.api_secret, testnet=True)
            
            # Programmatically synchronize system time offset with Binance server clock
            # to resolve recvWindow / clock drift issues automatically.
            import time
            server_time = self.client.get_server_time()['serverTime']
            local_time = int(time.time() * 1000)
            self.client.timestamp_offset = server_time - local_time
        except Exception as e:
            raise BinanceClientError(f"Failed to initialize Binance client: {e}") from e

    def get_raw_client(self) -> Client:
        """Returns the underlying python-binance Client instance."""
        return self.client
