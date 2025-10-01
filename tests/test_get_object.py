"""
Test cases for GET endpoints of the RESTful API.
"""
import allure
import pytest

from helpers import validator
from tests.base_test import OBJECTS_PATH, BaseTest


@allure.epic("Restful API")
@allure.feature("List All Objects")
@allure.severity(allure.severity_level.NORMAL)
class TestGetListOfAllObjects(BaseTest):
    """
    Test suite for getting the list of all objects using the GET endpoint.
    """

    @pytest.mark.smoke
    def test_should_list_all_default_objects(self):
        """
        Should list all default objects.
        """
        response = self.client.get(OBJECTS_PATH)
        validator.validate_status_code(response, 200)
        response_objects = response.json()
        validator.assert_true(
            len(response_objects) >= 1, "should list at least one object"
        )

@allure.epic("Restful API")
@allure.feature("List Objects By IDs")
@allure.severity(allure.severity_level.MINOR)
class TestGetListOfObjectsByIds(BaseTest):
    """
    Test suite for getting objects by IDs using the GET endpoint.
    """

    @pytest.mark.smoke
    def test_should_list_all_objects_for_given_valid_object_ids(self, custom_object):
        """Should list all objects for given valid object IDs"""
        object_id_params = {"id": ["1", "2", "3", custom_object["id"]]}
        response = self.client.get(OBJECTS_PATH, params=object_id_params)
        validator.validate_status_code(response, 200)
        response_objects = response.json()
        validator.assert_equals(
            [response_obj["id"] for response_obj in response_objects],
            object_id_params["id"],
        )

    def test_should_list_valid_objects_for_given_valid_and_invalid_object_ids(
        self, custom_object
    ):
        """
        Should list valid objects for given valid and invalid object IDs.
        """
        valid_object_ids = ["1", "2", custom_object["id"]]
        object_id_params = {"id": [*valid_object_ids, "invalid_object_id"]}
        response = self.client.get(OBJECTS_PATH, params=object_id_params)
        validator.validate_status_code(response, 200)
        response_objects = response.json()
        validator.assert_equals(
            valid_object_ids,
            [response_obj["id"] for response_obj in response_objects],
        )

    @pytest.mark.negative
    def test_should_return_404_no_object_found_for_given_all_invalid_object_ids(self):
        """
        Should return 404 no object found for given all invalid object IDs.
        """
        invalid_object_ids = ["invalid_object_id_1", "invalid_object_id_2"]
        object_id_params = {"id": invalid_object_ids}
        response = self.client.get(OBJECTS_PATH, params=object_id_params)
        validator.validate_status_code(response, 404)


@allure.epic("Restful API")
@allure.feature("Get Object By ID")
@allure.severity(allure.severity_level.CRITICAL)
class TestGetSingleObject(BaseTest):
    """
    Test suite for verifying the GET operations on single objects in the API.
    """

    def test_should_return_the_single_object_with_valid_default_object_id(
        self, get_random_default_object
    ):
        """Test that a GET request with a valid default object ID returns the correct object."""
        response = self.client.get(f"{OBJECTS_PATH}/{get_random_default_object['id']}")
        validator.validate_status_code(response, 200)
        response_object = response.json()
        validator.assert_equals(response_object, get_random_default_object)

    @pytest.mark.negative
    def test_should_return_404_for_the_invalid_object_id(self):
        """Test that a GET request with an invalid object ID returns a 404 error."""
        response = self.client.get(f"{OBJECTS_PATH}/invalid_object_id")
        validator.validate_status_code(response, 404)
        error_response = response.json()
        validator.assert_equals(
            error_response["error"], "Object with id=invalid_object_id was not found."
        )

    @pytest.mark.smoke
    def test_should_return_the_custom_object_created_by_object_id(self, custom_object):
        """Test that a custom object can be retrieved by object id."""
        response = self.client.get(f"{OBJECTS_PATH}/{custom_object['id']}")
        validator.validate_status_code(response, 200)
        response_object = response.json()
        for key, value in response_object.items():
            validator.assert_equals(
                value,
                custom_object[key],
                f"Mismatch for key '{key}': expected {custom_object[key]}, got {value}",
            )
