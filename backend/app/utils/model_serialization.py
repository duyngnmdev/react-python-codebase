"""Model serialization utilities for converting models to/from JSON"""

import json
import uuid
from datetime import datetime
from typing import Any, TypeVar

from app.db.base import BaseModel

T = TypeVar("T", bound=BaseModel)


def to_serializable(value: Any) -> Any:
    """
    Convert value to JSON-serializable format.
    Converts UUID objects to strings for safe serialization.

    Args:
        value: Value to convert (can be UUID, string, int, etc.)

    Returns:
        JSON-serializable value (UUIDs converted to strings)
    """
    if isinstance(value, uuid.UUID):
        return str(value)
    return value


def serialize_model_to_json(model_dict: dict[str, Any]) -> str:
    """
    Serialize model dictionary to JSON string, converting UUIDs and datetimes to strings

    Args:
        model_dict: Dictionary containing model data (typically from model.to_dict())

    Returns:
        JSON string with UUIDs and datetimes converted to strings
    """

    def convert_value(value: Any) -> Any:
        if isinstance(value, uuid.UUID):
            return str(value)
        if isinstance(value, datetime):
            return value.isoformat()
        return value

    serializable_dict = {k: convert_value(v) for k, v in model_dict.items()}
    return json.dumps(serializable_dict)


def deserialize_json_to_model[T](model_class: type[T], model_dict: dict[str, Any]) -> T:
    """
    Convert dictionary to SQLAlchemy model instance

    Args:
        model_class: The model class to instantiate (e.g., User)
        model_dict: Dictionary containing model data from JSON

    Returns:
        Model instance of the specified type
    """
    # Create a copy to avoid mutating the original dict
    converted_dict = model_dict.copy()

    # Convert string UUIDs back to UUID objects
    if isinstance(converted_dict.get("id"), str):
        converted_dict["id"] = uuid.UUID(converted_dict["id"])

    # Convert ISO format datetime strings back to datetime objects
    if isinstance(converted_dict.get("created_at"), str):
        converted_dict["created_at"] = datetime.fromisoformat(converted_dict["created_at"])
    if isinstance(converted_dict.get("updated_at"), str):
        converted_dict["updated_at"] = datetime.fromisoformat(converted_dict["updated_at"])

    # Create model instance with the converted values
    return model_class(**converted_dict)
