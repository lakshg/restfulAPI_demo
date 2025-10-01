"""
Dynamic test data generation utilities for RESTful API test automation.
Provides flexible data generators with realistic and customizable test data.
"""

import random
import string
from datetime import datetime, timedelta
from typing import Dict, List, Any, Optional
from dataclasses import dataclass
import uuid


@dataclass
class DeviceData:
    """Device data structure for test objects."""
    brand: str
    model: str
    year: int
    color: str
    price: float
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary format."""
        return {
            "brand": self.brand,
            "model": self.model,
            "year": self.year,
            "color": self.color,
            "price": self.price
        }


class TestDataGenerator:
    """Advanced test data generator with realistic and configurable data sets."""
    
    # Realistic data sets
    DEVICE_BRANDS = [
        "Apple", "Samsung", "Google", "Sony", "Microsoft", "Dell", "HP", "Lenovo",
        "ASUS", "Acer", "LG", "OnePlus", "Xiaomi", "Huawei", "Canon", "Nikon"
    ]
    
    DEVICE_MODELS = {
        "Apple": ["iPhone 15 Pro", "MacBook Air M2", "iPad Pro", "Apple Watch Series 9", "AirPods Pro"],
        "Samsung": ["Galaxy S24 Ultra", "Galaxy Tab S9", "Galaxy Watch 6", "Galaxy Buds Pro"],
        "Google": ["Pixel 8 Pro", "Pixel Tablet", "Pixel Watch 2", "Pixel Buds Pro"],
        "Sony": ["WH-1000XM5", "PlayStation 5", "Alpha A7R V", "Bravia XR TV"],
        "Microsoft": ["Surface Pro 9", "Surface Laptop 5", "Xbox Series X", "Surface Headphones"]
    }
    
    COLORS = [
        "Midnight Black", "Snow White", "Ocean Blue", "Forest Green", "Sunset Orange",
        "Rose Gold", "Space Gray", "Silver", "Purple", "Red", "Yellow", "Pink"
    ]
    
    PROGRAMMING_LANGUAGES = [
        "Python", "JavaScript", "Java", "C#", "Go", "Rust", "TypeScript",
        "Kotlin", "Swift", "PHP", "Ruby", "C++", "Scala", "Dart"
    ]
    
    TEST_FRAMEWORKS = {
        "Python": ["pytest", "unittest", "nose2", "testify"],
        "JavaScript": ["jest", "mocha", "cypress", "playwright"],
        "Java": ["junit", "testng", "cucumber", "spock"],
        "C#": ["nunit", "xunit", "mstest", "specflow"]
    }
    
    PACKAGE_MANAGERS = {
        "Python": ["pip", "conda", "poetry", "pipenv"],
        "JavaScript": ["npm", "yarn", "pnpm", "bun"],
        "Java": ["maven", "gradle", "sbt", "leiningen"],
        "C#": ["nuget", "paket", "dotnet"]
    }
    
    @classmethod
    def generate_random_string(cls, length: int = 10, prefix: str = "") -> str:
        """Generate a random string with optional prefix."""
        chars = string.ascii_letters + string.digits
        random_part = ''.join(random.choices(chars, k=length))
        return f"{prefix}{random_part}" if prefix else random_part
    
    @classmethod
    def generate_unique_name(cls, base_name: str = "Test Object") -> str:
        """Generate a unique object name with timestamp."""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")[:-3]
        return f"{base_name} - {timestamp}"
    
    @classmethod
    def generate_device_data(cls, device_type: str = "random") -> DeviceData:
        """Generate realistic device data."""
        if device_type == "random" or device_type not in cls.DEVICE_BRANDS:
            brand = random.choice(cls.DEVICE_BRANDS)
        else:
            brand = device_type
        
        models = cls.DEVICE_MODELS.get(brand, [f"{brand} Model {i}" for i in range(1, 6)])
        model = random.choice(models)
        
        return DeviceData(
            brand=brand,
            model=model,
            year=random.randint(2020, 2025),
            color=random.choice(cls.COLORS),
            price=round(random.uniform(99.99, 2999.99), 2)
        )
    
    @classmethod
    def generate_programming_data(cls, language: Optional[str] = None) -> Dict[str, str]:
        """Generate programming-related test data."""
        if not language or language not in cls.PROGRAMMING_LANGUAGES:
            language = random.choice(cls.PROGRAMMING_LANGUAGES)
        
        frameworks = cls.TEST_FRAMEWORKS.get(language, ["generic-framework"])
        managers = cls.PACKAGE_MANAGERS.get(language, ["generic-manager"])
        
        return {
            "language": language,
            "testFramework": random.choice(frameworks),
            "packageManager": random.choice(managers),
            "version": f"{random.randint(1, 5)}.{random.randint(0, 20)}.{random.randint(0, 10)}"
        }
    
    @classmethod
    def generate_custom_object_data(cls, object_type: str = "device") -> Dict[str, Any]:
        """Generate comprehensive custom object data."""
        base_data = {
            "name": cls.generate_unique_name(f"Custom {object_type.title()}"),
            "id": str(uuid.uuid4()),
            "createdBy": f"test_user_{random.randint(1000, 9999)}",
            "tags": random.sample(["automation", "testing", "api", "development", "qa"], 
                                random.randint(1, 3))
        }
        
        if object_type == "device":
            device = cls.generate_device_data()
            base_data["data"] = device.to_dict()
        elif object_type == "programming":
            base_data["data"] = cls.generate_programming_data()
        else:
            # Generic data structure
            base_data["data"] = {
                "type": object_type,
                "description": f"Test {object_type} for automation",
                "status": random.choice(["active", "inactive", "pending"]),
                "priority": random.choice(["low", "medium", "high"]),
                "metadata": {
                    "generated": datetime.now().isoformat(),
                    "environment": "test"
                }
            }
        
        return base_data
    
    @classmethod
    def generate_update_data(cls, original_data: Dict[str, Any], 
                           update_type: str = "partial") -> Dict[str, Any]:
        """Generate data for update operations."""
        if update_type == "partial":
            # Partial update - modify some fields
            update_data = {}
            if "name" in original_data:
                update_data["name"] = f"UPDATED - {original_data['name']}"
            
            if "data" in original_data and isinstance(original_data["data"], dict):
                update_data["data"] = original_data["data"].copy()
                # Add or modify some fields
                update_data["data"]["lastModified"] = datetime.now().isoformat()
                update_data["data"]["version"] = f"v{random.randint(1, 10)}.{random.randint(0, 9)}"
                
                # Add random field
                random_fields = ["status", "priority", "category", "owner"]
                field_name = random.choice(random_fields)
                update_data["data"][field_name] = cls.generate_random_string(8)
            
            return update_data
        
        elif update_type == "full":
            # Full update - replace most data
            updated_data = original_data.copy()
            updated_data["name"] = f"FULL_UPDATE - {cls.generate_unique_name()}"
            if "data" in updated_data:
                updated_data["data"]["updatedAt"] = datetime.now().isoformat()
                updated_data["data"]["updateType"] = "full_replacement"
            return updated_data
        
        else:
            raise ValueError(f"Unknown update_type: {update_type}")
    
    @classmethod
    def generate_invalid_data_samples(cls) -> List[Dict[str, Any]]:
        """Generate various invalid data samples for negative testing."""
        return [
            {},  # Empty object
            {"name": ""},  # Empty name
            {"name": None},  # Null name
            {"name": "x" * 1000},  # Too long name
            {"data": "invalid_data_type"},  # Invalid data type
            {"data": None},  # Null data
            {"invalid_field": "value"},  # Invalid field
            {
                "name": "Valid Name",
                "data": {
                    "nested": {
                        "too": {
                            "deep": {
                                "structure": "value"
                            }
                        }
                    }
                }
            }  # Too deeply nested
        ]
    
    @classmethod
    def generate_test_batch(cls, count: int, object_type: str = "device") -> List[Dict[str, Any]]:
        """Generate a batch of test objects for bulk operations."""
        return [cls.generate_custom_object_data(object_type) for _ in range(count)]
    
    @classmethod
    def generate_performance_test_data(cls, size_mb: float = 1.0) -> Dict[str, Any]:
        """Generate large data for performance testing."""
        # Calculate approximate string length for target size
        target_chars = int(size_mb * 1024 * 1024)  # Convert MB to approximate character count
        
        large_string = cls.generate_random_string(target_chars)
        
        return {
            "name": f"Performance Test Object - {datetime.now().isoformat()}",
            "data": {
                "large_payload": large_string,
                "metadata": {
                    "size_mb": size_mb,
                    "generated_at": datetime.now().isoformat(),
                    "purpose": "performance_testing"
                }
            }
        }