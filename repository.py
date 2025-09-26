from product import Product
from database import DatabaseConnection
from datetime import datetime


class ProductRepository:
    '''Класс-репозиторий для доступа к БД товаров'''

    def __init__(self, connection: DatabaseConnection):
        self.connection = connection

    def create_product(self, product: Product):
        """Добавление товара"""
        conn = self.connection.get_connection()
        cursor = conn.cursor()

        cursor.execute('''
            INSERT INTO products (name, description, price, quantity, category)
            VALUES (%s, %s, %s, %s, %s)
            RETURNING id, created_at, updated_at
        ''', (product.name, product.description, product.price, product.quantity, product.category))

        result = cursor.fetchone()
        product.id = result[0]
        product.created_at = result[1]
        product.updated_at = result[2]

        conn.commit()
        cursor.close()
        conn.close()

        return product

    def get_all(self):
        """Получить все товары"""
        conn = self.connection.get_connection()
        cursor = conn.cursor()

        cursor.execute("SELECT * FROM products ORDER BY id")
        rows = cursor.fetchall()

        products = []
        for row in rows:
            products.append(Product(
                id=row[0],
                name=row[1],
                description=row[2],
                price=row[3],
                quantity=row[4],
                category=row[5],
                created_at=row[6],
                updated_at=row[7]
            ))

        cursor.close()
        conn.close()
        return products

    def get_by_id(self, product_id: int):
        """Получить товар по идентификатору"""
        conn = self.connection.get_connection()
        cursor = conn.cursor()

        cursor.execute("SELECT * FROM products WHERE id = %s", (product_id,))
        row = cursor.fetchone()

        cursor.close()
        conn.close()

        if row:
            return Product(
                id=row[0],
                name=row[1],
                description=row[2],
                price=row[3],
                quantity=row[4],
                category=row[5],
                created_at=row[6],
                updated_at=row[7]
            )
        return None

    def update_product(self, product: Product):
        """Изменить существующий товар"""
        conn = self.connection.get_connection()
        cursor = conn.cursor()

        cursor.execute('''
            UPDATE products
            SET name = %s, description = %s, price = %s, 
                quantity = %s, category = %s, updated_at = CURRENT_TIMESTAMP
            WHERE id = %s
            RETURNING updated_at
        ''', (product.name, product.description, product.price,
              product.quantity, product.category, product.id))

        result = cursor.fetchone()
        product.updated_at = result[0]
        conn.commit()

        cursor.close()
        conn.close()

        return product

    def delete_product(self, product_id: int):
        """Удалить товар"""
        conn = self.connection.get_connection()
        cursor = conn.cursor()

        cursor.execute('DELETE FROM products WHERE id = %s', (product_id,))
        conn.commit()
        deleted = cursor.rowcount > 0

        cursor.close()
        conn.close()

        return deleted

    def update_quantity(self, product_id: int, new_quantity: int):
        """Обновить количество товара на складе"""
        conn = self.connection.get_connection()
        cursor = conn.cursor()

        cursor.execute('''
            UPDATE products 
            SET quantity = %s, updated_at = CURRENT_TIMESTAMP 
            WHERE id = %s
        ''', (new_quantity, product_id))

        conn.commit()
        updated = cursor.rowcount > 0

        cursor.close()
        conn.close()

        return updated

    def get_by_category(self, category: str):
        """Получить товары по категории"""
        conn = self.connection.get_connection()
        cursor = conn.cursor()

        cursor.execute("SELECT * FROM products WHERE category = %s ORDER BY name", (category,))
        rows = cursor.fetchall()

        products = []
        for row in rows:
            products.append(Product(
                id=row[0],
                name=row[1],
                description=row[2],
                price=row[3],
                quantity=row[4],
                category=row[5],
                created_at=row[6],
                updated_at=row[7]
            ))

        cursor.close()
        conn.close()
        return products