"""
Configuration management for RESTful API test automation.
Supports environment variables and multiple environments.
"""

import os
from dataclasses import dataclass
from typing import Dict, Optional


@dataclass
class APIConfig:
    """API configuration settings."""
    base_url: str
    timeout: int = 30
    retry_count: int = 3
    retry_delay: float = 1.0
    max_retry_delay: float = 10.0


@dataclass
class TestConfig:
    """Test execution configuration."""
    environment: str
    parallel_workers: int = 4
    test_data_cleanup: bool = True
    generate_screenshots: bool = False
    slow_test_threshold: float = 5.0


class ConfigManager:
    """Centralized configuration manager supporting multiple environments."""
    
    # Environment-specific configurations
    ENVIRONMENTS: Dict[str, APIConfig] = {
        "dev": APIConfig(
            base_url="https://api.restful-api.dev",
            timeout=30,
            retry_count=3
        ),
        "staging": APIConfig(
            base_url="https://staging-api.restful-api.dev",
            timeout=45,
            retry_count=5
        ),
        "prod": APIConfig(
            base_url="https://api.restful-api.dev",
            timeout=60,
            retry_count=2
        )
    }
    
    def __init__(self):
        """Initialize configuration manager with environment detection."""
        self.environment = self._get_environment()
        self.api_config = self._get_api_config()
        self.test_config = self._get_test_config()
    
    def _get_environment(self) -> str:
        """Get current environment from environment variable or default to 'dev'."""
        return os.getenv("TEST_ENV", "dev").lower()
    
    def _get_api_config(self) -> APIConfig:
        """Get API configuration for current environment."""
        env_config = self.ENVIRONMENTS.get(self.environment)
        if not env_config:
            raise ValueError(f"Unknown environment: {self.environment}")
        
        # Override with environment variables if provided
        return APIConfig(
            base_url=os.getenv("API_BASE_URL", env_config.base_url),
            timeout=int(os.getenv("API_TIMEOUT", env_config.timeout)),
            retry_count=int(os.getenv("API_RETRY_COUNT", env_config.retry_count)),
            retry_delay=float(os.getenv("API_RETRY_DELAY", env_config.retry_delay)),
            max_retry_delay=float(os.getenv("API_MAX_RETRY_DELAY", env_config.max_retry_delay))
        )
    
    def _get_test_config(self) -> TestConfig:
        """Get test execution configuration."""
        return TestConfig(
            environment=self.environment,
            parallel_workers=int(os.getenv("PARALLEL_WORKERS", 4)),
            test_data_cleanup=os.getenv("TEST_DATA_CLEANUP", "true").lower() == "true",
            generate_screenshots=os.getenv("GENERATE_SCREENSHOTS", "false").lower() == "true",
            slow_test_threshold=float(os.getenv("SLOW_TEST_THRESHOLD", 5.0))
        )
    
    def get_base_url(self) -> str:
        """Get the base URL for API requests."""
        return self.api_config.base_url
    
    def get_timeout(self) -> int:
        """Get the request timeout value."""
        return self.api_config.timeout
    
    def should_cleanup_test_data(self) -> bool:
        """Check if test data should be cleaned up after tests."""
        return self.test_config.test_data_cleanup


# Global configuration instance
config = ConfigManager()