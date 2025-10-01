"""
Test cases for DELETE object endpoint of the RESTful API.
"""
import allure
import pytest

from helpers import validator
from tests.base_test import OBJECTS_PATH, BaseTest

@allure.epic("Restful API")
@allure.feature("Delete Object")
@allure.severity(allure.severity_level.MINOR)
class TestDeleteObject(BaseTest):
    """
    Test suite for deleting objects using the DELETE endpoint.
    """

    deleted_object_id = None

    @pytest.mark.smoke
    @pytest.mark.dependency(name="Delete Custom Object")
    def test_should_delete_a_custom_object_successfully(self, custom_object):
        """
        Should delete a custom object successfully.
        """
        object_id_to_delete = custom_object["id"]
        response = self.client.delete(f"{OBJECTS_PATH}/{object_id_to_delete}")
        validator.validate_status_code(response, 200)
        message_response = response.json()
        validator.assert_equals(
            message_response["message"],
            f"Object with id = {object_id_to_delete} has been deleted.",
        )
        self.deleted_object_id = object_id_to_delete

    @pytest.mark.negative
    @pytest.mark.dependency(depends=["Delete Custom Object"])
    def test_should_return_404_when_deleting_a_non_existent_object(self):
        """
        Should return 404 when deleting a non-existent object.
        """
        response = self.client.delete(f"{OBJECTS_PATH}/{self.deleted_object_id}")
        validator.validate_status_code(response, 404)
        error_response = response.json()
        validator.assert_equals(
            error_response["error"],
            f"Object with id = {self.deleted_object_id} doesn't exist.",
        )

    @pytest.mark.negative
    def test_should_not_allow_deletion_of_a_default_object(
        self, get_random_default_object
    ):
        """
        Should not allow deletion of a default object.
        """
        object_id_to_delete = get_random_default_object["id"]
        response = self.client.delete(f"{OBJECTS_PATH}/{object_id_to_delete}")
        validator.validate_status_code(response, 405)
        error_response = response.json()
        validator.assert_in_value(
            f"{object_id_to_delete} is a reserved id and the data object of it cannot be deleted",
            error_response["error"],
        )
