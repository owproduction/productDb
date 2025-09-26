from database import DatabaseConfig, DatabaseConnection
from migrations import MigrationManager
from repository import ProductRepository
from service import ProductService
from product import Product
from fastapi import FastAPI, HTTPException, Query
from typing import List, Optional

# Инициализация
## Конфигурация БД
db_config = DatabaseConfig(
    'warehousedb',  # изменил название БД
    '192.168.133.20',
    'postgres',
    '123Secret_a',
    5432
)
db_connection = DatabaseConnection(db_config)

## Миграции
migration_manager = MigrationManager(db_config)
migration_manager.create_tables()

## Репозиторий и сервис
repository = ProductRepository(db_connection)
service = ProductService(repository)

app = FastAPI(
    title="Warehouse API",
    description="API для управления складом товаров"
)


@app.get("/")
async def root():
    return {"message": "Warehouse Management System API"}


@app.get("/products", response_model=List[Product])
async def get_products():
    try:
        return service.get_all_products()
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Ошибка при получении товаров: {str(e)}")


@app.get("/products/{product_id}")
async def get_product(product_id: int):
    try:
        product = service.get_product_by_id(product_id)
        if not product:
            raise HTTPException(status_code=404, detail="Товар не найден")
        return product
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Ошибка при получении товара: {str(e)}")


@app.post("/products")
async def create_product(product_data: dict):
    try:
        # Валидация
        required_fields = ["name", "price", "quantity"]
        for field in required_fields:
            if field not in product_data:
                raise HTTPException(status_code=400, detail=f"Отсутствует обязательное поле: {field}")

        product = Product(
            name=product_data['name'],
            description=product_data.get('description', ''),
            price=product_data['price'],
            quantity=product_data['quantity'],
            category=product_data.get('category', '')
        )

        created_product = service.create_product(product)
        return created_product

    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Ошибка при добавлении товара: {str(e)}")


@app.put("/products/{product_id}")
async def update_product(product_id: int, product_data: dict):
    try:
        product = service.get_product_by_id(product_id)
        if not product:
            raise HTTPException(status_code=404, detail="Товар не найден")

        # Обновляем поля
        if 'name' in product_data:
            product.name = product_data['name']
        if 'description' in product_data:
            product.description = product_data['description']
        if 'price' in product_data:
            product.price = product_data['price']
        if 'quantity' in product_data:
            product.quantity = product_data['quantity']
        if 'category' in product_data:
            product.category = product_data['category']

        updated_product = service.update_product(product)
        return updated_product

    except HTTPException:
        raise
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Ошибка при обновлении товара: {str(e)}")


@app.patch("/products/{product_id}/quantity")
async def update_product_quantity(product_id: int, quantity_data: dict):
    try:
        if 'quantity' not in quantity_data:
            raise HTTPException(status_code=400, detail="Отсутствует поле 'quantity'")

        new_quantity = quantity_data['quantity']
        success = service.update_product_quantity(product_id, new_quantity)

        if not success:
            raise HTTPException(status_code=404, detail="Товар не найден")

        return {"message": "Количество товара обновлено", "product_id": product_id, "new_quantity": new_quantity}

    except HTTPException:
        raise
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Ошибка при обновлении количества: {str(e)}")


@app.delete("/products/{product_id}")
async def delete_product(product_id: int):
    try:
        success = service.delete_product(product_id)
        if not success:
            raise HTTPException(status_code=404, detail="Товар не найден")

        return {"message": "Товар удален", "product_id": product_id}

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Ошибка при удалении товара: {str(e)}")


@app.get("/products/category/{category}")
async def get_products_by_category(category: str):
    try:
        products = service.get_products_by_category(category)
        return products
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Ошибка при получении товаров по категории: {str(e)}")


@app.get("/products/alert/low-stock")
async def get_low_stock_products(threshold: int = Query(10, ge=0)):
    try:
        products = service.get_low_stock_products(threshold)
        return products
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Ошибка при получении товаров с низким запасом: {str(e)}")


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8080)