import sqlite3
import uuid
from datetime import datetime
from validations import validate_price_quantity, CustomValidationError


def place_order(customer_id, items):
    """
    items should be a list of dictionaries, e.g., [{'product_id': 'uuid', 'quantity': 2}]
    """
    conn = sqlite3.connect('ecommerce.db')
    cursor = conn.cursor()

    try:
        order_id = str(uuid.uuid4())
        order_date = datetime.now().isoformat()
        total_amount = 0

        # 1. Verify customer exists
        cursor.execute("SELECT 1 FROM Customers WHERE customer_id = ?", (customer_id,))
        if not cursor.fetchone():
            raise CustomValidationError("Customer does not exist.")

        # 2. Process each item in the order
        for item in items:
            product_id = item.get('product_id')
            qty = item.get('quantity', 0)
            validate_price_quantity(qty, "Quantity")

            # Check current stock and price
            cursor.execute("SELECT price, stock FROM Products WHERE product_id = ?", (product_id,))
            product = cursor.fetchone()
            if not product:
                raise CustomValidationError(f"Product {product_id} not found.")

            price, current_stock = product
            if current_stock < qty:
                raise CustomValidationError(f"Insufficient stock for product {product_id}.")

            # Calculate total and deduct stock
            total_amount += (price * qty)
            new_stock = current_stock - qty

            # Update the inventory
            cursor.execute("UPDATE Products SET stock = ? WHERE product_id = ?", (new_stock, product_id))

            # Record the specific item in the order
            order_item_id = str(uuid.uuid4())
            cursor.execute(
                "INSERT INTO Order_items (order_item_id, order_id, product_id, quantity, price) VALUES (?, ?, ?, ?, ?)",
                (order_item_id, order_id, product_id, qty, price)
            )

        # 3. Save the final Order record
        cursor.execute(
            "INSERT INTO Orders (order_id, customer_id, order_date, status, total_amount) VALUES (?, ?, ?, 'NEW', ?)",
            (order_id, customer_id, order_date, total_amount)
        )

        conn.commit()  # Save all changes together
        return {"order_id": order_id, "total_amount": total_amount}

    except Exception as e:
        conn.rollback()  # If anything fails, revert all database changes
        raise e
    finally:
        conn.close()