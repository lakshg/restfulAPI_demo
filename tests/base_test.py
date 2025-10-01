"""
Enhanced BaseTest Class with advanced fixtures and utilities.
Provides comprehensive test infrastructure with dynamic data generation and validation.
"""

import random
from datetime import datetime
from typing import Dict, Any, List, Optional

import pytest

from config import config
from helpers import validator
from helpers.api_client import APIClient
from helpers.test_data_generator import TestDataGenerator

# API Endpoints
OBJECTS_PATH = "/objects"
HEALTH_PATH = "/health"  # Common health check endpoint


class BaseTest:
    """
    Enhanced BaseTest providing comprehensive test infrastructure and utilities.
    
    Features:
    - Dynamic test data generation
    - Automatic test data cleanup
    - Performance monitoring
    - Enhanced validation methods
    - Configurable environment support
    
    Attributes:
        client (APIClient): Enhanced API client with retry logic and performance tracking.
        data_generator (TestDataGenerator): Instance for generating dynamic test data.
        created_objects (List[str]): Track objects created during tests for cleanup.
    """

    client: APIClient
    data_generator: TestDataGenerator
    created_objects: List[str] = []

    @pytest.fixture(scope="class", autouse=True)
    def init_api_client(self, request, api_client, test_data_generator):
        """
        Enhanced initialization with API client and test data generator.
        
        Args:
            request: Pytest request object.
            api_client: Configured API client fixture.
            test_data_generator: Test data generator fixture.
        """
        request.cls.client = api_client
        request.cls.data_generator = test_data_generator
        request.cls.created_objects = []
        
        # Log test class initialization
        class_name = request.cls.__name__
        validator.logger.info(f"Initializing test class: {class_name}")
        validator.logger.info(f"Environment: {config.environment}")
    
    def track_created_object(self, obj_id: str) -> None:
        """
        Track created objects for potential cleanup.
        
        Args:
            obj_id (str): The ID of the created object.
        """
        self.created_objects.append(obj_id)
        validator.logger.debug(f"Tracking created object: {obj_id}")
    
    def validate_standard_object_structure(self, obj: Dict[str, Any], 
                                         context: str = "") -> None:
        """
        Validate standard object structure with common fields.
        
        Args:
            obj (Dict[str, Any]): Object to validate.
            context (str): Additional context for validation.
        """
        required_fields = ["id", "name"]
        validator.validate_json_structure(obj, required_fields, context)
        
        # Validate field types
        field_types = {
            "id": str,
            "name": str
        }
        if "data" in obj:
            field_types["data"] = dict
        if "createdAt" in obj:
            field_types["createdAt"] = str
        if "updatedAt" in obj:
            field_types["updatedAt"] = str
            
        validator.validate_field_types(obj, field_types, context)

    @pytest.fixture
    def custom_object(self, init_api_client, performance_monitor):
        """
        Enhanced fixture that creates a custom object with dynamic data generation.
        
        Returns:
            Dict[str, Any]: Created object with comprehensive validation.
        """
        # Generate dynamic test data
        object_data = self.data_generator.generate_custom_object_data("programming")
        
        # Remove ID from request (server should generate it)
        request_data = {k: v for k, v in object_data.items() if k != "id"}
        
        validator.logger.info(f"Creating custom object: {request_data['name']}")
        
        response = self.client.post(OBJECTS_PATH, json=request_data)
        validator.validate_status_code(response, 200, "Custom Object Creation")
        validator.validate_content_type(response)
        validator.validate_response_time(response, 5.0, "Object Creation")
        
        response_object = response.json()
        
        # Enhanced validation
        self.validate_standard_object_structure(response_object, "Custom Object")
        
        # Validate that returned data matches request (exclude fields not returned by API)
        excluded_fields = {"createdBy", "tags"}  # Fields not returned by API
        for key, value in request_data.items():
            if key not in excluded_fields:
                validator.assert_equals(response_object[key], value, f"Custom Object Field: {key}")
        
        # Track for cleanup
        if "id" in response_object:
            self.track_created_object(response_object["id"])
        
        validator.logger.info(f"Successfully created object: {response_object.get('id', 'unknown')}")
        return response_object

    @pytest.fixture
    def get_random_default_object(self, init_api_client, performance_monitor):
        """
        Enhanced fixture that retrieves and validates default objects from the API.
        
        Returns:
            Dict[str, Any]: Random default object with validation.
        """
        validator.logger.info("Fetching default objects from API")
        
        response = self.client.get(OBJECTS_PATH)
        validator.validate_status_code(response, 200, "Get Default Objects")
        validator.validate_content_type(response)
        validator.validate_response_time(response, 3.0, "Get Objects")
        
        default_objects = response.json()
        
        # Enhanced validation
        if not isinstance(default_objects, list):
            raise ValueError("Expected list of objects but got different type")
        
        if len(default_objects) == 0:
            raise ValueError("Default Objects list is empty")
        
        # Log statistics
        validator.logger.info(f"Found {len(default_objects)} default objects")
        
        # Select and validate random object
        selected_object = random.choice(default_objects)
        self.validate_standard_object_structure(selected_object, "Random Default Object")
        
        validator.logger.info(f"Selected random object: {selected_object.get('id', 'unknown')}")
        return selected_object
    
    @pytest.fixture
    def device_test_object(self, init_api_client):
        """
        Create a test object with device data for hardware-related tests.
        
        Returns:
            Dict[str, Any]: Created device object.
        """
        device_data = self.data_generator.generate_custom_object_data("device")
        request_data = {k: v for k, v in device_data.items() if k != "id"}
        
        validator.logger.info(f"Creating device object: {request_data['name']}")
        
        response = self.client.post(OBJECTS_PATH, json=request_data)
        validator.validate_successful_response(response, "Device Object Creation")
        
        response_object = response.json()
        self.validate_standard_object_structure(response_object, "Device Object")
        
        if "id" in response_object:
            self.track_created_object(response_object["id"])
        
        return response_object
    
    @pytest.fixture
    def batch_test_objects(self, init_api_client):
        """
        Create multiple test objects for batch operation testing.
        
        Returns:
            List[Dict[str, Any]]: List of created objects.
        """
        batch_size = 3  # Configurable batch size
        objects = []
        
        validator.logger.info(f"Creating batch of {batch_size} test objects")
        
        for i in range(batch_size):
            obj_data = self.data_generator.generate_custom_object_data()
            request_data = {k: v for k, v in obj_data.items() if k != "id"}
            
            response = self.client.post(OBJECTS_PATH, json=request_data)
            validator.validate_successful_response(response, f"Batch Object {i+1}")
            
            response_object = response.json()
            if "id" in response_object:
                self.track_created_object(response_object["id"])
            
            objects.append(response_object)
        
        validator.logger.info(f"Successfully created {len(objects)} batch objects")
        return objects
