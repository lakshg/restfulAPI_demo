"""
Test utilities and helper functions for RESTful API test automation.
Provides common operations, data management, and test support functions.
"""

import json
import logging
import time
from typing import Dict, Any, List, Optional, Callable
from datetime import datetime, timedelta

from helpers.api_client import APIClient
from helpers import validator

logger = logging.getLogger(__name__)


class TestUtils:
    """Utility class providing helper methods for test operations."""
    
    @staticmethod
    def wait_for_condition(condition_func: Callable[[], bool], 
                          timeout_seconds: int = 30,
                          check_interval: float = 1.0,
                          description: str = "condition") -> bool:
        """
        Wait for a condition to become true within a timeout period.
        
        Args:
            condition_func: Function that returns True when condition is met.
            timeout_seconds: Maximum time to wait in seconds.
            check_interval: Time between checks in seconds.
            description: Description of what we're waiting for.
            
        Returns:
            bool: True if condition was met, False if timeout occurred.
        """
        start_time = time.time()
        logger.info(f"Waiting for {description} (timeout: {timeout_seconds}s)")
        
        while time.time() - start_time < timeout_seconds:
            try:
                if condition_func():
                    elapsed = time.time() - start_time
                    logger.info(f"{description} met after {elapsed:.2f}s")
                    return True
            except Exception as e:
                logger.debug(f"Condition check failed: {str(e)}")
            
            time.sleep(check_interval)
        
        elapsed = time.time() - start_time
        logger.warning(f"Timeout waiting for {description} after {elapsed:.2f}s")
        return False
    
    @staticmethod
    def retry_operation(operation_func: Callable, 
                       max_retries: int = 3,
                       delay_seconds: float = 1.0,
                       backoff_multiplier: float = 2.0,
                       description: str = "operation") -> Any:
        """
        Retry an operation with exponential backoff.
        
        Args:
            operation_func: Function to retry.
            max_retries: Maximum number of retry attempts.
            delay_seconds: Initial delay between retries.
            backoff_multiplier: Multiplier for delay on each retry.
            description: Description of the operation.
            
        Returns:
            Any: Result of the successful operation.
            
        Raises:
            Exception: Last exception if all retries failed.
        """
        last_exception = None
        current_delay = delay_seconds
        
        for attempt in range(max_retries + 1):
            try:
                if attempt > 0:
                    logger.info(f"Retry {attempt}/{max_retries} for {description}")
                
                result = operation_func()
                
                if attempt > 0:
                    logger.info(f"{description} succeeded on retry {attempt}")
                
                return result
                
            except Exception as e:
                last_exception = e
                
                if attempt < max_retries:
                    logger.warning(f"{description} failed (attempt {attempt + 1}): {str(e)}")
                    logger.info(f"Waiting {current_delay:.1f}s before retry")
                    time.sleep(current_delay)
                    current_delay *= backoff_multiplier
                else:
                    logger.error(f"{description} failed after {max_retries} retries")
        
        raise last_exception
    
    @staticmethod
    def compare_json_objects(obj1: Dict[str, Any], obj2: Dict[str, Any],
                           ignore_fields: Optional[List[str]] = None) -> Dict[str, Any]:
        """
        Compare two JSON objects and return differences.
        
        Args:
            obj1: First object to compare.
            obj2: Second object to compare.
            ignore_fields: List of fields to ignore in comparison.
            
        Returns:
            Dict with comparison results including differences.
        """
        ignore_fields = ignore_fields or []
        differences = {}
        all_keys = set(obj1.keys()) | set(obj2.keys())
        
        for key in all_keys:
            if key in ignore_fields:
                continue
                
            if key not in obj1:
                differences[f"missing_in_obj1_{key}"] = obj2[key]
            elif key not in obj2:
                differences[f"missing_in_obj2_{key}"] = obj1[key]
            elif obj1[key] != obj2[key]:
                differences[f"different_{key}"] = {
                    "obj1": obj1[key],
                    "obj2": obj2[key]
                }
        
        return {
            "has_differences": len(differences) > 0,
            "differences": differences,
            "compared_fields": len(all_keys) - len(ignore_fields)
        }
    
    @staticmethod
    def extract_ids_from_objects(objects: List[Dict[str, Any]], 
                               id_field: str = "id") -> List[str]:
        """
        Extract ID values from a list of objects.
        
        Args:
            objects: List of objects containing ID fields.
            id_field: Name of the ID field.
            
        Returns:
            List of extracted ID values.
        """
        ids = []
        for obj in objects:
            if id_field in obj:
                ids.append(str(obj[id_field]))
            else:
                logger.warning(f"Object missing {id_field} field: {obj}")
        
        logger.debug(f"Extracted {len(ids)} IDs from {len(objects)} objects")
        return ids
    
    @staticmethod
    def validate_response_schema(response_data: Dict[str, Any],
                               expected_schema: Dict[str, Any]) -> bool:
        """
        Validate response data against a simple schema definition.
        
        Args:
            response_data: Data to validate.
            expected_schema: Schema definition with field types.
            
        Returns:
            bool: True if validation passes.
        """
        try:
            for field, expected_type in expected_schema.items():
                if field not in response_data:
                    logger.error(f"Missing required field: {field}")
                    return False
                
                actual_value = response_data[field]
                if not isinstance(actual_value, expected_type):
                    logger.error(f"Field {field}: expected {expected_type.__name__}, "
                               f"got {type(actual_value).__name__}")
                    return False
            
            logger.debug("Schema validation passed")
            return True
            
        except Exception as e:
            logger.error(f"Schema validation error: {str(e)}")
            return False


class DataCleanupManager:
    """Manages cleanup of test data and resources."""
    
    def __init__(self, api_client: APIClient):
        """
        Initialize cleanup manager with API client.
        
        Args:
            api_client: API client for making cleanup requests.
        """
        self.client = api_client
        self.tracked_objects: List[str] = []
        self.cleanup_errors: List[str] = []
    
    def track_object(self, object_id: str) -> None:
        """
        Track an object for cleanup.
        
        Args:
            object_id: ID of the object to track.
        """
        self.tracked_objects.append(object_id)
        logger.debug(f"Tracking object for cleanup: {object_id}")
    
    def cleanup_all(self, endpoint_template: str = "/objects/{id}") -> Dict[str, Any]:
        """
        Clean up all tracked objects.
        
        Args:
            endpoint_template: URL template for deletion (must contain {id}).
            
        Returns:
            Dict with cleanup results.
        """
        if not self.tracked_objects:
            logger.info("No objects to clean up")
            return {"cleaned": 0, "errors": 0, "total": 0}
        
        logger.info(f"Starting cleanup of {len(self.tracked_objects)} objects")
        
        cleaned_count = 0
        error_count = 0
        
        for obj_id in self.tracked_objects:
            try:
                endpoint = endpoint_template.format(id=obj_id)
                response = self.client.delete(endpoint)
                
                if response.status_code in [200, 204, 404]:  # 404 = already deleted
                    cleaned_count += 1
                    logger.debug(f"Cleaned up object: {obj_id}")
                else:
                    error_count += 1
                    error_msg = f"Failed to delete {obj_id}: HTTP {response.status_code}"
                    self.cleanup_errors.append(error_msg)
                    logger.warning(f"{error_msg}")
                    
            except Exception as e:
                error_count += 1
                error_msg = f"Exception deleting {obj_id}: {str(e)}"
                self.cleanup_errors.append(error_msg)
                logger.warning(f"{error_msg}")
        
        results = {
            "cleaned": cleaned_count,
            "errors": error_count,
            "total": len(self.tracked_objects),
            "error_details": self.cleanup_errors
        }
        
        if error_count == 0:
            logger.info(f"Successfully cleaned up all {cleaned_count} objects")
        else:
            logger.warning(f"Cleanup completed with {error_count} errors out of {len(self.tracked_objects)} objects")
        
        # Reset tracking
        self.tracked_objects.clear()
        self.cleanup_errors.clear()
        
        return results


class PerformanceTracker:
    """Tracks and analyzes performance metrics during testing."""
    
    def __init__(self):
        """Initialize performance tracker."""
        self.metrics: List[Dict[str, Any]] = []
        self.thresholds = {
            "fast": 1.0,      # < 1s
            "acceptable": 3.0, # < 3s
            "slow": 5.0       # < 5s
        }
    
    def record_operation(self, operation_name: str, duration_seconds: float,
                        additional_data: Optional[Dict[str, Any]] = None) -> None:
        """
        Record a performance measurement.
        
        Args:
            operation_name: Name of the operation measured.
            duration_seconds: Duration in seconds.
            additional_data: Additional metrics to store.
        """
        metric = {
            "operation": operation_name,
            "duration": duration_seconds,
            "timestamp": datetime.now().isoformat(),
            "category": self._categorize_performance(duration_seconds)
        }
        
        if additional_data:
            metric.update(additional_data)
        
        self.metrics.append(metric)
        
        # Log performance
        logger.info(f"{operation_name}: {duration_seconds:.3f}s ({metric['category']})")
    
    def _categorize_performance(self, duration: float) -> str:
        """Categorize performance based on duration."""
        if duration < self.thresholds["fast"]:
            return "fast"
        elif duration < self.thresholds["acceptable"]:
            return "acceptable"
        elif duration < self.thresholds["slow"]:
            return "slow"
        else:
            return "very_slow"
    
    def get_summary(self) -> Dict[str, Any]:
        """
        Get performance summary statistics.
        
        Returns:
            Dict with performance summary.
        """
        if not self.metrics:
            return {"total_operations": 0}
        
        durations = [m["duration"] for m in self.metrics]
        categories = {}
        
        for metric in self.metrics:
            cat = metric["category"]
            categories[cat] = categories.get(cat, 0) + 1
        
        return {
            "total_operations": len(self.metrics),
            "avg_duration": sum(durations) / len(durations),
            "min_duration": min(durations),
            "max_duration": max(durations),
            "categories": categories,
            "slowest_operations": sorted(
                self.metrics, 
                key=lambda x: x["duration"], 
                reverse=True
            )[:5]
        }