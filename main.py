# See PyCharm help at https://www.jetbrains.com/help/pycharm/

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


if __name__ == '__main__':
    app.run(debug=True, port=5000)