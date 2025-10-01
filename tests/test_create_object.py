"""
Test cases for POST Add object endpoint of the RESTful API.
"""

from datetime import datetime

import allure
import pytest

from helpers import validator
from tests.base_test import OBJECTS_PATH, BaseTest


@allure.epic("Restful API")
@allure.feature("Create Object")
@allure.severity(allure.severity_level.CRITICAL)
class TestPostAddObject(BaseTest):
    """
    Test suite for creating objects using the POST endpoint.
    """

    object_data = {
        "name": f"Custom Object - {datetime.now().isoformat()}",
        "data": {
            "Version": "Git & Github",
            "CI/CD": "Github Actions Workflow",
            "Reporting": "pytest-html",
        },
    }

    @pytest.mark.smoke
    def test_should_able_to_create_object_with_name_and_data(self):
        """
        Should be able to create object with name and data fields and return 200 OK.
        """

        response = self.client.post(OBJECTS_PATH, json=self.object_data)
        validator.validate_status_code(response, 200)
        response_object = response.json()
        for key, value in self.object_data.items():
            validator.assert_equals(response_object[key], value)

    @pytest.mark.negative
    def test_should_not_allow_to_create_object_with_same_name(self):
        """
        Should not allow to create object with same name.
        """
        response = self.client.post(OBJECTS_PATH, json=self.object_data)
        validator.validate_status_code(response, 409)

    @pytest.mark.negative
    def test_should_not_allow_empty_object_creation(self):
        """
        Should not allow empty object creation.
        """
        response = self.client.post(OBJECTS_PATH, json={})
        validator.validate_status_code(response, 400)

    @pytest.mark.negative
    def test_should_not_allow_object_without_name_field(self):
        """
        Should not allow object without name field.
        """
        response = self.client.post(OBJECTS_PATH, json={"object_name": "Object value"})
        validator.validate_status_code(response, 400)
