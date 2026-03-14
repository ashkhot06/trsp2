from typing import Optional, List
from .models import Product

# Тестовые данные для задания 3.2
_sample_products = [
    Product(product_id=123, name="Smartphone", category="Electronics", price=599.99),
    Product(product_id=456, name="Phone Case", category="Accessories", price=19.99),
    Product(product_id=789, name="Iphone", category="Electronics", price=1299.99),
    Product(product_id=101, name="Headphones", category="Accessories", price=99.99),
    Product(product_id=202, name="Smartwatch", category="Electronics", price=299.99)
]

products_dict = {p.product_id: p for p in _sample_products}


def get_product_by_id(product_id: int) -> Optional[Product]:
    """Получить продукт по ID"""
    return products_dict.get(product_id)


def search_products(keyword: str, category: Optional[str] = None, limit: int = 10) -> List[Product]:
    """Поиск продуктов"""
    results = []
    keyword_lower = keyword.lower()
    
    for product in _sample_products:
        if keyword_lower in product.name.lower():
            if category and product.category.lower() != category.lower():
                continue
            results.append(product)
    
    return results[:limit]


def get_all_products() -> List[Product]:
    """Получить все продукты"""
    return _sample_products