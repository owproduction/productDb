from repository import ProductRepository
from product import Product


class ProductService:
    def __init__(self, repository: ProductRepository):
        self.repository = repository

    def create_product(self, product: Product):

        if not product.name or product.price < 0 or product.quantity < 0:
            raise ValueError("Некорректные данные товара")

        return self.repository.create_product(product)

    def get_all_products(self):
        return self.repository.get_all()

    def get_product_by_id(self, product_id: int):
        return self.repository.get_by_id(product_id)

    def update_product(self, product: Product):
        if not product.name or product.price < 0 or product.quantity < 0:
            raise ValueError("Некорректные данные товара")

        return self.repository.update_product(product)

    def delete_product(self, product_id: int):
        return self.repository.delete_product(product_id)

    def update_product_quantity(self, product_id: int, new_quantity: int):
        if new_quantity < 0:
            raise ValueError("Количество не может быть отрицательным")

        return self.repository.update_quantity(product_id, new_quantity)

    def get_products_by_category(self, category: str):
        return self.repository.get_by_category(category)

    def get_low_stock_products(self, threshold: int = 10):
        all_products = self.repository.get_all()
        return [product for product in all_products if product.quantity <= threshold]