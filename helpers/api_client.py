"""
Enhanced API client module for RESTful API test automation.
Provides a robust APIClient class with retry logic, timeout handling, and comprehensive logging.
"""

import logging
import time
from typing import Optional, Dict, Any
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

logger = logging.getLogger(__name__)


class APIClient(requests.Session):
    """
    Enhanced API client extending requests.Session for robust RESTful API testing.
    Features:
    - Automatic retries with exponential backoff
    - Configurable timeouts
    - Comprehensive request/response logging
    - Performance metrics tracking
    - Custom error handling
    """

    def __init__(
        self, 
        base_url: str, 
        base_path: str = "",
        timeout: int = 30,
        retry_count: int = 3,
        retry_delay: float = 1.0,
        max_retry_delay: float = 10.0
    ):
        """
        Initialize the enhanced APIClient with comprehensive configuration.

        Args:
            base_url (str): The base URL for the API.
            base_path (str, optional): The base path for the API endpoints. Defaults to "".
            timeout (int): Request timeout in seconds. Defaults to 30.
            retry_count (int): Number of retry attempts. Defaults to 3.
            retry_delay (float): Initial delay between retries in seconds. Defaults to 1.0.
            max_retry_delay (float): Maximum delay between retries in seconds. Defaults to 10.0.
        """
        super().__init__()
        self.base_url = base_url.rstrip("/") + "/"
        self.base_path = base_path.rstrip("/") + "/" if base_path else ""
        self.timeout = timeout
        self.retry_count = retry_count
        self.retry_delay = retry_delay
        self.max_retry_delay = max_retry_delay
        self.last_response = None
        self.performance_metrics: Dict[str, Any] = {}
        
        # Configure retry strategy
        self._setup_retry_strategy()
        
        # Setup hooks
        self.hooks["response"].append(self.log_response)
        self.hooks["response"].append(self.track_performance)
    
    def _setup_retry_strategy(self):
        """Configure retry strategy for HTTP requests."""
        retry_strategy = Retry(
            total=self.retry_count,
            status_forcelist=[429, 500, 502, 503, 504],
            allowed_methods=["HEAD", "GET", "PUT", "DELETE", "OPTIONS", "TRACE"],
            backoff_factor=self.retry_delay,
            raise_on_redirect=False,
            raise_on_status=False
        )
        
        adapter = HTTPAdapter(max_retries=retry_strategy)
        self.mount("http://", adapter)
        self.mount("https://", adapter)

    def request(self, method, url, *args, **kwargs):
        """
        Make an enhanced HTTP request with automatic URL construction and timeout handling.

        Args:
            method (str): HTTP method (GET, POST, etc.).
            url (str): Endpoint or full URL.
            *args: Additional positional arguments for requests.Session.request.
            **kwargs: Additional keyword arguments for requests.Session.request.

        Returns:
            requests.Response: The HTTP response object.

        Raises:
            requests.exceptions.RequestException: For various request failures.
        """
        # Construct full URL if relative
        if not url.startswith(("https://", "http://")):
            url = f'{self.base_url}{self.base_path}{url.lstrip("/")}'
        
        # Set default timeout if not provided
        if 'timeout' not in kwargs:
            kwargs['timeout'] = self.timeout
        
        # Record start time for performance tracking
        start_time = time.time()
        
        try:
            response = super().request(method, url, *args, **kwargs)
            return response
        except requests.exceptions.Timeout as e:
            logger.error(f"Request timeout after {self.timeout}s for {method} {url}")
            raise
        except requests.exceptions.ConnectionError as e:
            logger.error(f"Connection error for {method} {url}: {str(e)}")
            raise
        except requests.exceptions.RequestException as e:
            logger.error(f"Request failed for {method} {url}: {str(e)}")
            raise
        finally:
            # Track request duration
            duration = time.time() - start_time
            self.performance_metrics[f"{method}_{url}"] = duration

    def log_response(self, response: requests.Response, *args, **kwargs):
        """
        Enhanced logging of HTTP request and response details with structured information.

        Args:
            response (requests.Response): The HTTP response object.
        """
        self.last_response = response
        request = response.request
        
        # Log request details
        logger.debug("=== REQUEST DETAILS ===")
        logger.debug("Method: %s", request.method)
        logger.debug("URL: %s", request.url)
        logger.debug("Headers: %s", dict(request.headers))
        logger.debug("Body: %s", request.body)
        
        # Main request/response log
        logger.info(
            "%s : %s -> %s (%s ms)",
            request.method,
            request.url,
            response.status_code,
            round(response.elapsed.total_seconds() * 1000, 2)
        )
        
        # Log response details
        logger.debug("=== RESPONSE DETAILS ===")
        logger.debug("Status: %s", response.status_code)
        logger.debug("Headers: %s", dict(response.headers))
        logger.debug("Body: %s", response.text[:1000] + "..." if len(response.text) > 1000 else response.text)
    
    def track_performance(self, response: requests.Response, *args, **kwargs):
        """
        Track performance metrics for API requests.

        Args:
            response (requests.Response): The HTTP response object.
        """
        duration_ms = response.elapsed.total_seconds() * 1000
        endpoint = f"{response.request.method}_{response.request.path_url}"
        
        if endpoint not in self.performance_metrics:
            self.performance_metrics[endpoint] = []
        
        self.performance_metrics[endpoint].append({
            'duration_ms': duration_ms,
            'status_code': response.status_code,
            'timestamp': time.time()
        })
        
        # Log slow requests
        if duration_ms > 3000:  # 3 seconds threshold
            logger.warning(f"Slow request detected: {endpoint} took {duration_ms:.2f}ms")
    
    def get_performance_stats(self) -> Dict[str, Any]:
        """
        Get performance statistics for all tracked requests.

        Returns:
            Dict[str, Any]: Performance statistics including averages, min/max times.
        """
        stats = {}
        for endpoint, metrics in self.performance_metrics.items():
            if isinstance(metrics, list):
                durations = [m['duration_ms'] for m in metrics]
                stats[endpoint] = {
                    'avg_duration_ms': sum(durations) / len(durations),
                    'min_duration_ms': min(durations),
                    'max_duration_ms': max(durations),
                    'request_count': len(durations)
                }
        return stats
