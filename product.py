import sqlite3
import uuid
from validations import validate_price_quantity, CustomValidationError


def create_product(name, category, price, stock):
    if not name:
        raise CustomValidationError("Product name cannot be empty.")
    validate_price_quantity(price, "Price")
    if stock < 0:
        raise CustomValidationError("Stock cannot be negative.")

    product_id = str(uuid.uuid4())

    conn = sqlite3.connect('ecommerce.db')
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO Products (product_id, name, category, price, stock) VALUES (?, ?, ?, ?, ?)",
        (product_id, name, category, price, stock)
    )
    conn.commit()
    conn.close()
    return product_id