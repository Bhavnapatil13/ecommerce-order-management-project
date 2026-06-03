# See PyCharm help at https://www.jetbrains.com/help/pycharm/
import sqlite3

from flask import Flask, request, jsonify
from customer import create_customer
from product import create_product
from order import place_order
from validations import CustomValidationError

app = Flask(__name__)


@app.route('/api/customers', methods=['POST'])
def add_customer():
    data = request.json
    try:
        cust_id = create_customer(
            data.get('name', ''),
            data.get('email', ''),
            data.get('phone', ''),
            data.get('city', '')
        )
        return jsonify({"message": "Customer created successfully", "customer_id": cust_id}), 201
    except CustomValidationError as e:
        return jsonify({"error": str(e)}), 400
    except Exception as e:
        return jsonify({"error": "Internal server error"}), 500


@app.route('/api/customers', methods=['GET'])
def get_customers():
    conn = sqlite3.connect('ecommerce.db')
    cursor = conn.cursor()

    try:
        cursor.execute("SELECT customer_id, name, email, phone, city FROM Customers")
        rows = cursor.fetchall()

        customer_list = []
        for row in rows:
            customer_list.append({
                "customer_id": row[0],
                "name": row[1],
                "email": row[2],
                "phone": row[3],
                "city": row[4]
            })

        return jsonify(customer_list), 200

    except Exception as e:
        return jsonify({"error": "Failed to fetch customers"}), 500
    finally:
        conn.close()

@app.route('/api/products', methods=['POST'])
def add_product():
    data = request.json
    try:
        prod_id = create_product(
            data.get('name', ''),
            data.get('category', ''),
            float(data.get('price', 0)),
            int(data.get('stock', 0))
        )
        return jsonify({"message": "Product created successfully", "product_id": prod_id}), 201
    except CustomValidationError as e:
        return jsonify({"error": str(e)}), 400
    except ValueError:
        return jsonify({"error": "Invalid data type for price or stock"}), 400
    except Exception as e:
        return jsonify({"error": "Internal server error"}), 500


@app.route('/api/products', methods=['GET'])
def get_products():
    conn = sqlite3.connect('ecommerce.db')
    cursor = conn.cursor()

    try:
        cursor.execute("SELECT product_id, name, category, price, stock FROM Products")
        rows = cursor.fetchall()

        product_list = []
        for row in rows:
            product_list.append({
                "product_id": row[0],
                "name": row[1],
                "category": row[2],
                "price": row[3],
                "stock": row[4]
            })

        return jsonify(product_list), 200

    except sqlite3.Error as e:
        return jsonify({"error": "Database error occurred"}), 500
    finally:
        conn.close()

@app.route('/api/orders', methods=['POST'])
def create_order():
    data = request.json
    try:
        customer_id = data.get('customer_id')
        items = data.get('items', [])

        if not customer_id or not items:
            return jsonify({"error": "Customer ID and items are required"}), 400

        result = place_order(customer_id, items)
        return jsonify({"message": "Order placed successfully", "data": result}), 201
    except CustomValidationError as e:
        return jsonify({"error": str(e)}), 400
    except Exception as e:
        return jsonify({"error": "Internal server error"}), 500


@app.route('/api/orders', methods=['GET'])
def get_orders():
    conn = sqlite3.connect('ecommerce.db')
    cursor = conn.cursor()

    try:
        cursor.execute("SELECT order_id, customer_id, order_date, status, total_amount FROM Orders")
        rows = cursor.fetchall()

        order_list = []
        for row in rows:
            order_list.append({
                "order_id": row[0],
                "customer_id": row[1],
                "order_date": row[2],
                "status": row[3],
                "total_amount": row[4]
            })

        return jsonify(order_list), 200

    except sqlite3.Error as e:
        return jsonify({"error": "Database error occurred"}), 500
    finally:
        conn.close()


if __name__ == '__main__':
    app.run(debug=True, port=5000)