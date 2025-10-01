"""
Enhanced pytest configuration and fixtures for RESTful API test automation.
Provides reusable fixtures with dynamic configuration and comprehensive setup.
"""

import logging
import os
from typing import Generator

import pytest

from config import config
from helpers.api_client import APIClient
from helpers.test_data_generator import TestDataGenerator

logger = logging.getLogger(__name__)


@pytest.fixture(scope="session", autouse=True)
def setup_test_environment():
    """
    Session-level setup for test environment configuration and logging.
    """
    logger.info(f"Starting test session with environment: {config.environment}")
    logger.info(f"API Base URL: {config.get_base_url()}")
    logger.info(f"Request Timeout: {config.get_timeout()}s")
    logger.info(f"Retry Count: {config.api_config.retry_count}")
    
    # Set up test data cleanup if enabled
    if config.should_cleanup_test_data():
        logger.info("Test data cleanup is ENABLED")
    else:
        logger.info("Test data cleanup is DISABLED")


@pytest.fixture(scope="module")
def api_client() -> Generator[APIClient, None, None]:
    """
    Enhanced fixture providing a configured APIClient instance for tests.
    
    Returns:
        APIClient: Configured API client with retry logic and performance tracking.
    """
    logger.info(f"Initializing API client for {config.get_base_url()}")
    
    client = APIClient(
        base_url=config.get_base_url(),
        timeout=config.get_timeout(),
        retry_count=config.api_config.retry_count,
        retry_delay=config.api_config.retry_delay,
        max_retry_delay=config.api_config.max_retry_delay
    )
    
    yield client
    
    # Log performance stats after module completion
    stats = client.get_performance_stats()
    if stats:
        logger.info("API Performance Statistics:")
        for endpoint, metrics in stats.items():
            logger.info(f"  {endpoint}: {metrics['avg_duration_ms']:.2f}ms avg, "
                       f"{metrics['request_count']} requests")


@pytest.fixture(scope="class")
def test_data_generator() -> TestDataGenerator:
    """
    Fixture providing the test data generator instance.
    
    Returns:
        TestDataGenerator: Instance for generating test data.
    """
    return TestDataGenerator()


@pytest.fixture
def cleanup_created_objects(api_client):
    """
    Fixture to track and cleanup created test objects.
    """
    created_objects = []
    
    def track_object(obj_id: str):
        """Add object ID to cleanup list."""
        created_objects.append(obj_id)
        logger.debug(f"Tracking object for cleanup: {obj_id}")
    
    # Provide the tracking function to the test
    yield track_object
    
    # Cleanup after test if enabled
    if config.should_cleanup_test_data() and created_objects:
        logger.info(f"Cleaning up {len(created_objects)} test objects")
        for obj_id in created_objects:
            try:
                response = api_client.delete(f"/objects/{obj_id}")
                if response.status_code in [200, 204, 404]:  # 404 means already deleted
                    logger.debug(f"Cleaned up object: {obj_id}")
                else:
                    logger.warning(f"Failed to cleanup object {obj_id}: {response.status_code}")
            except Exception as e:
                logger.warning(f"Cleanup error for {obj_id}: {str(e)}")


@pytest.fixture(scope="function")
def performance_monitor():
    """
    Fixture to monitor test performance and log slow tests.
    """
    import time
    start_time = time.time()
    
    yield
    
    duration = time.time() - start_time
    threshold = config.test_config.slow_test_threshold
    
    if duration > threshold:
        logger.warning(f"Slow test detected: {duration:.2f}s (threshold: {threshold}s)")
    else:
        logger.debug(f"Test completed in {duration:.2f}s")


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    """
    Pytest hook to log detailed API request and response information on test failure.
    """
    outcome = yield
    rep = outcome.get_result()
    if rep.when in ["setup", "call"] and rep.failed:
        rep_api_client = item.funcargs.get("api_client")
        if rep_api_client and hasattr(rep_api_client, "last_response"):
            resp = rep_api_client.last_response
            if resp is not None:
                request = resp.request
                logging.error(
                    "===== API Request on failure =====\nMethod: %s\nURL: %s\nHeaders: %s\nBody: %s\n",
                    request.method,
                    request.url,
                    dict(request.headers),
                    request.body,
                )
                logging.error(
                    "===== API Response on failure =====\nStatus Code: %s\nHeaders: %s\nBody: %s\n",
                    resp.status_code,
                    dict(resp.headers),
                    resp.text,
                )
