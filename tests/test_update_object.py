"""
Test cases for PUT and PATCH endpoints of the RESTful API.
This module contains tests for updating and partially updating objects.
"""

import allure
import pytest

from helpers import validator
from tests.base_test import OBJECTS_PATH, BaseTest


@allure.epic("Restful API")
@allure.feature("Update Object")
@allure.severity(allure.severity_level.NORMAL)
class TestPutUpdateObject(BaseTest):
    """
    Test suite for updating objects using the PUT endpoint.
    """

    @pytest.mark.smoke
    def test_should_able_to_update_a_custom_object_on_fields_name_and_data(
        self, custom_object
    ):
        """
        Should be able to update a custom object on fields name and data.
        Checks that the object is updated and the response matches the update.
        """
        update_object = {**custom_object}
        del update_object["createdAt"]
        custom_object["name"] = f"Updated - {update_object['name']}"
        update_object["data"] = {
            **update_object["data"],
            "extra_field": "add extra field",
        }
        response = self.client.put(
            f"{OBJECTS_PATH}/{update_object['id']}", json=update_object
        )
        validator.validate_status_code(response, 200)
        response_object = response.json()
        validator.is_resource_updated_now(response_object.pop("updatedAt"))
        validator.assert_equals(response_object, update_object)

    @pytest.mark.negative
    def test_should_not_allow_to_update_default_object(self, get_random_default_object):
        """
        Should not allow updating a default object (reserved id).
        Expects a 405 status and appropriate error message.
        """
        random_object = get_random_default_object
        random_object["name"] = f"Updated - {random_object['name']}"
        response = self.client.put(
            f"{OBJECTS_PATH}/{random_object['id']}", json=random_object
        )
        validator.validate_status_code(response, 405)
        error_response = response.json()
        validator.assert_in_value(
            f"{random_object['id']} is a reserved id and the data object of it cannot be overridden",
            error_response["error"],
        )

    @pytest.mark.negative
    def test_should_not_allow_empty_object_update(self, custom_object):
        """
        Should not allow empty object update.
        Expects a 400 status code.
        """
        response = self.client.put(f"{OBJECTS_PATH}/{custom_object['id']}", json={})
        validator.validate_status_code(response, 400)


@allure.epic("Restful API")
@allure.feature("Update Object - Partial (PATCH)")
@allure.severity(allure.severity_level.MINOR)
class TestPatchPartiallyUpdateObject(BaseTest):
    """
    Test suite for partially updating objects using the PATCH endpoint.
    """

    @pytest.mark.smoke
    def test_should_allow_to_partially_update_custom_object(self, custom_object):
        """
        Should allow partial update of a custom object.
        Checks that only the provided fields are updated.
        """
        update_object = custom_object
        del update_object["createdAt"]
        name_to_update = f'PARTIAL Update - {custom_object["name"]}'
        response = self.client.patch(
            f"{OBJECTS_PATH}/{custom_object['id']}",
            json={"name": name_to_update},
        )
        validator.validate_status_code(response, 200)
        update_object["name"] = name_to_update
        response_object = response.json()
        validator.is_resource_updated_now(response_object.pop("updatedAt"))
        validator.assert_equals(response_object, update_object)

    @pytest.mark.negative
    def test_should_not_allow_partially_update_default_object(
        self, get_random_default_object
    ):
        """
        Should not allow partial update of a default object (reserved id).
        Expects a 405 status and appropriate error message.
        """
        response = self.client.patch(
            f"{OBJECTS_PATH}/{get_random_default_object['id']}",
            json={"name": "PARTIAL Update - Default Object"},
        )
        validator.validate_status_code(response, 405)
        error_response = response.json()
        validator.assert_in_value(
            f"{get_random_default_object['id']} is a reserved id and the data object of it cannot be overridden",
            error_response["error"],
        )

    @pytest.mark.negative
    def test_should_not_allow_empty_patch_update(self, custom_object):
        """
        Should not allow empty patch update.
        Expects a 400 status code.
        """
        response = self.client.put(f"{OBJECTS_PATH}/{custom_object['id']}", json={})
        validator.validate_status_code(response, 400)
