# импортируем все нужные библиотеки
from fastapi import FastAPI, HTTPException, Depends, Query, Path, Body
from pydantic import BaseModel, AfterValidator, Field, HttpUrl
from enum import Enum
from fastapi.security import APIKeyHeader, HTTPBasic, HTTPBasicCredentials
from secrets import compare_digest
from auth import get_key, get_user, admin_only
from database import db, save_db
from typing import Annotated, Literal
from valid import check_valid_id
import random
from for_classes import image, Image, Item, read_url, Model, FilterParams, User

# создаём список для /checking/
data = {
    "isbn-9781529046137": "The Hitchhiker's Guide to the Galaxy",
    "imdb-tt0371724": "The Hitchhiker's Guide to the Galaxy",
    "isbn-9781439512982": "Isaac Asimov: The Complete Stories, Vol. 2"
}

# Функция для регистрации эндпойнтов
def register_endpoints(app: FastAPI):
    @app.post("/index-weights/")
    async def create_index_weights(weights: Query(dict[int, float])):
        return weights
    #простой ввод данных и плюс один параметр не список а простой ввод
    @app.put("/user_and_item/")
    async def user_and_item(item :  Item, user : User, importance: Annotated[int, Body()], images: list[image]):
        result = {"item" : item, "user" : user, "importance" : importance, "Images" : images}
        return result
    
    #эндпойнт для проверки правильности написания параметра в get запросе
    @app.get("/only_fixedquery/")
    async def once_fixdquery(q: Annotated[str | None, Query(pattern = "^fixedquery$")]):
        return q
    
    #здесь находятся многие параметры query
    @app.get("/for_q/")
    async def once_q(q : Annotated[list[str], Query(min_ligth = 3, alias = "item_query", deprecated = True)] = ["foo", "bar"]):
        register = {"q" : q}
        return register
    
    #определяет что ты написал в путь если не a или e тогда он выдаёт ошибку
    @app.get("/models/{model}")
    async def get_model(model: Model):
        # model: Model -- проверяет, что значение из Enum
        if model == Model.a:
                return ["haaaallo a"]
        return ["hello e"]

    #принимает только url
    @app.put("/get_url/")
    async def get_url(get_url:read_url):
        return get_url
    
    # Эндпойнт для главной страницы
    @app.get("/")
    async def root():
        return {"message": "Hello World"}

    # Эндпойнт с path-параметром item_id (часть URL)
    # Например, /items/5 вернёт {"item_id": 5}
    @app.get("/items/{item_id}")
    async def read_item(item_id: int = Path(title="The ID of the item to get", ge=1), q : str = None, size : Annotated[float | None, Query(gt=0, lt=10.5)] = None, key=Depends(get_key)):
        # item_id: int -- параметр должен быть числом
        result = {"item_id" : item_id}
        if q:
            result.update({"q" : q})
        if size:
            result.update({"size" : size})
        return result

    @app.post("/images_multiple")
    async def create_multiple_images(images: list[Image]):
        return images

    #здесь всё в перемешку |: и он пока ничего не обновляет
    @app.put("/items/{item_id}")
    async def update_item(item_id: Annotated[int, Path(title = "The ID of the item to get", ge=1, le=1000)], item: Annotated[Item | None, Body(embed = True)] = None, q: Annotated[str | None, Query(title= "Query string", description="this is q", min_length= 3, max_length = 50)]=None):
        result = {"item_id" : item_id}
        if q:
            result.update({"q":q})
        if item:
            result.update({**item.model_dump()})
        return result

    #этот эндпоинт возращает значение если овтаризация удалась
    @app.get("/users/me")
    async def read_user_me(user: str = Depends(get_user)):
        return {"user_id" : user}

# Эндпойнт только для админа
    @app.get("/admin/")
    async def admin_only_point(user: str = Depends(admin_only)):
        return {"message" : "Welcome, admin"}

    #в этом коде ничего не отображается в swager значения можно ввести только через ссылку
    @app.get("/not_openapi/")
    async def nothing_openapi(hidden_query :  Annotated[str | None, Query(include_in_schema = False)] = None):
        if hidden_query:
            return {"hidden_query" : hidden_query}
        return {"hidden_query" : "Not found"}

    #простая версия прошлой авторизации
    @app.get("/users/{user_id}")
    async def read_user(user_id: str):
        return {"user_id" : user_id}

    #через него добовлять данные в json
    @app.post("/items/")
    async def create_item(item: Item):
        #проверяем цену
        # .dict() превращает Pydantic-модель в обычный Python-словарь (dict)
        db.append(item.dict())
        save_db(db)
        return item

    #простотр данных из json файла
    @app.get("/items/")
    async def read_item():
        return db

    #проверяет правильно ли введено id 
    @app.get("/checking/")
    async def checking(id : Annotated[str | None,  AfterValidator(check_valid_id)] = None ):
        if id:
            item = data.get(id)
        else:
            id, item = random.choice(list(data.items()))
        return {"id" : id, "item" : item}

    #функция с query параметрами в классе
    @app.get("/filter/")
    async def filter(filter_query : Annotated[FilterParams, Query()]):
        return filter_query
