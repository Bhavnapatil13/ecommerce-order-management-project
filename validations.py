import re

class CustomValidationError(Exception):
    """Custom exception raised for all validation failures."""
    pass

def validate_email(email):
    """Checks if the email matches a standard format using regex."""
    pattern = r'^[\w\.-]+@[\w\.-]+\.\w+$'
    if not re.match(pattern, email):
        raise CustomValidationError("Invalid email format.")

def validate_phone(phone):
    """Ensures the phone number contains exactly 10 digits."""
    if not (phone.isdigit() and len(phone) == 10):
        raise CustomValidationError("Phone number must be exactly 10 digits.")

def validate_price_quantity(value, field_name):
    """Ensures prices and quantities are strictly greater than zero."""
    if float(value) <= 0:
        raise CustomValidationError(f"{field_name} must be greater than 0.")

def validate_status_transition(current_status, new_status):
    """Prevents invalid order status updates, like canceling a completed order."""
    if current_status == 'COMPLETED' and new_status == 'CANCELLED':
        raise CustomValidationError("Cannot cancel a completed order.")
    if new_status not in ['NEW', 'CANCELLED', 'COMPLETED']:
        raise CustomValidationError("Invalid status.")