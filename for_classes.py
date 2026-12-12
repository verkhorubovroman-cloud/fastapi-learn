from pydantic import BaseModel, Field, HttpUrl
from typing import Literal
from enum import Enum
class image(BaseModel):
    url: HttpUrl
    name: str


class Image(BaseModel):
    url: str
    name: str


# создаём класс для значениий только которые могут быть обозначены
class Item(BaseModel):
    name: str
    price: float = Field(gt=0, lt=100, description="The price must be greater than zero or no later than a hundred")
    description: str | None = Field(default=None, title="The description of the item",
                                    max_length=300)  # Описание — строка или ничего
    tax: float | None = None
    tags: list[str] = list()
    imag: Image | None = None
    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "name": "Foo",
                    "description": "A very nice Item",
                    "price": 35.4,
                    "tax": 3.2,
                    "tags": ["Foolean", "foogear"],
                    "imag": {"url": "https://roma.com",
                             "name": "roma"}
                }
            ]
        }
    }


class read_url(BaseModel):
    imag: list[image] | None = None
    next: list[Item]


# Определяем Enum — список разрешённых значений

class Model(str, Enum):
    a = "a"  # Разрешённое значение "a"
    b = "e"  # Разрешённое значение "e"


# query параметры
class FilterParams(BaseModel):
    model_config = {"extra": "forbid"}

    limit: int = Field(100, gt=0, le=100)
    offset: int = Field(0, ge=0)
    order_by: Literal["created_at", "updated_at"] = "created_at"
    tags: list[str] = []


class User(BaseModel):
    username: str
    full_name: str | None = None
