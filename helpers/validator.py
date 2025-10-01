import logging
import json
from datetime import datetime

logger = logging.getLogger(__name__)

def _assert_with_log(condition, message):
    try:
        assert condition, message
        logger.info(f"Assertion Pass: {message}")
    except AssertionError:
        logger.error(f"Assertion Fail: {message}")
        raise

def assert_equals(actual, expected, message: str = None):
    if not message:
        message = f"Expected: {expected} Actual: {actual}"
    _assert_with_log(actual == expected, message)

def assert_contains(value, in_value, message: str = None):
    if not message:
        message = f"Expected '{value}' to be in '{in_value}'"
    _assert_with_log(value in in_value, message)

def validate_status_code(response, expected_status_code, context=""):
    """Validates the status code of the API response."""
    actual_status_code = response.status_code
    message = f"StatusCode => Expected: {expected_status_code} Actual: {actual_status_code}"
    if context:
        message = f"{context} - {message}"
    _assert_with_log(actual_status_code == expected_status_code, message)

def _to_json_object(json_string, allow_failure=False):
    try:
        return json.loads(json_string)
    except json.JSONDecodeError as e:
        if allow_failure:
            logger.debug(f"JSON parsing failed: {str(e)}")
            return None
        logger.error(f"Invalid JSON: {json_string}")
        raise

def is_resource_updated_now(updated_at_string):
    """Validates if the resource updatedAt field is recent (within the last 10 seconds)."""
    updated_at = datetime.fromisoformat(updated_at_string.replace("Z", "+00:00"))
    current_time = datetime.now(updated_at.tzinfo)
    time_diff = (current_time - updated_at).total_seconds()
    message = f"Resource was not updated recently. Time difference: {time_diff} seconds"
    _assert_with_log(0 <= time_diff <= 10, message)


def assert_true(condition, message):
    """Assert that a condition is true"""
    _assert_with_log(condition, message)

def assert_in_value(substring, full_string, message):
    """Assert that a substring is contained within a full string"""
    _assert_with_log(substring in full_string, message)


def validate_successful_response(response, context=""):
    """Validate that the response indicates success (2xx status codes)."""
    actual_status_code = response.status_code
    message = f"Status code {actual_status_code} not in success range [200, 299]"
    
    if context:
        message = f"{context} - {message}"
    
    _assert_with_log(200 <= actual_status_code <= 299, message)


def validate_content_type(response, expected_content_type="application/json", context=""):
    """Validate that the response has the expected content type."""
    actual_content_type = response.headers.get("Content-Type", "").split(";")[0].strip()
    message = f"Content-Type => Expected: {expected_content_type} Actual: {actual_content_type}"
    
    if context:
        message = f"{context} - {message}"
    
    _assert_with_log(actual_content_type == expected_content_type, message)


def validate_response_time(response, max_time_seconds, context=""):
    """Validate that the response time is within acceptable limits."""
    if hasattr(response, 'elapsed'):
        response_time = response.elapsed.total_seconds()
        message = f"Response time {response_time:.2f}s exceeds limit of {max_time_seconds}s"
        
        if context:
            message = f"{context} - {message}"
        
        _assert_with_log(response_time <= max_time_seconds, message)
    else:
        logger.warning(f"Response object does not have elapsed time information")


def validate_json_structure(obj, required_fields, context=""):
    """Validate that a JSON object contains all required fields."""
    missing_fields = []
    
    for field in required_fields:
        if field not in obj:
            missing_fields.append(field)
    
    if missing_fields:
        message = f"Missing required fields: {missing_fields}"
        if context:
            message = f"{context} - {message}"
        _assert_with_log(False, message)
    else:
        message = f"All required fields present: {required_fields}"
        if context:
            message = f"{context} - {message}"
        logger.info(f"Assertion Pass: {message}")


def validate_field_types(obj, field_types, context=""):
    """Validate that JSON object fields have the expected types. Allows None values for optional fields."""
    type_errors = []
    
    for field, expected_type in field_types.items():
        if field in obj:
            actual_value = obj[field]
            # Allow None values for data field as some default objects have null data
            if actual_value is None and field == "data":
                continue
            
            actual_type = type(actual_value)
            if not isinstance(actual_value, expected_type):
                type_errors.append(f"{field}: expected {expected_type.__name__}, got {actual_type.__name__}")
    
    if type_errors:
        message = f"Field type validation failed: {type_errors}"
        if context:
            message = f"{context} - {message}"
        _assert_with_log(False, message)
    else:
        message = f"All field types valid"
        if context:
            message = f"{context} - {message}"
        logger.info(f"Assertion Pass: {message}")


def assert_in_value(value, container, message: str = None):
    """Assert that a value is contained in a container (list, dict, string, etc.)."""
    if not message:
        message = f"Expected '{value}' to be in '{container}'"
    _assert_with_log(value in container, message)
