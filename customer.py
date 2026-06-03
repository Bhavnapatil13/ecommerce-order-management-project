import sqlite3
import uuid
from datetime import datetime
from validations import validate_email, validate_phone, CustomValidationError

def create_customer(name, email, phone, city):
    if len(name) < 3:
        raise CustomValidationError("Name must be at least 3 characters.")
    validate_email(email)
    validate_phone(phone)

    customer_id = str(uuid.uuid4())
    created_at = datetime.now().isoformat()

    conn = sqlite3.connect('ecommerce.db')
    cursor = conn.cursor()
    try:
        cursor.execute(
            "INSERT INTO Customers (customer_id, name, email, phone, city, created_at) VALUES (?, ?, ?, ?, ?, ?)",
            (customer_id, name, email, phone, city, created_at)
        )
        conn.commit()
        return customer_id
    except sqlite3.IntegrityError:
        raise CustomValidationError("Email must be unique.")
    finally:
        conn.close()