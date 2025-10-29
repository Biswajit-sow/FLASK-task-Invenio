cleafrom flask import Flask, request, jsonify
from models import db, Customer, Order, OrderItem
from datetime import datetime

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///orders.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db.init_app(app)

# Create tables
with app.app_context():
    db.create_all()


# ==================== CUSTOMER APIs ====================

@app.route('/customers', methods=['POST'])
def create_customer():
    """Create a new customer"""
    try:
        data = request.get_json()

        # Validate required fields
        if not data.get('name') or not data.get('email'):
            return jsonify({'error': 'Name and email are required'}), 400

        # Check if email already exists
        if Customer.query.filter_by(email=data['email']).first():
            return jsonify({'error': 'Email already exists'}), 400

        customer = Customer(
            name=data['name'],
            email=data['email']
        )
        db.session.add(customer)
        db.session.commit()

        return jsonify({'message': 'Customer created successfully', 'customer': customer.to_dict()}), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500


@app.route('/customers', methods=['GET'])
def get_all_customers():
    """Get all customers"""
    customers = Customer.query.all()
    return jsonify({'customers': [customer.to_dict() for customer in customers]}), 200


@app.route('/customers/<int:customer_id>', methods=['GET'])
def get_customer(customer_id):
    """Get a specific customer by ID"""
    customer = Customer.query.get(customer_id)
    if not customer:
        return jsonify({'error': 'Customer not found'}), 404
    return jsonify({'customer': customer.to_dict()}), 200


@app.route('/customers/<int:customer_id>', methods=['PUT'])
def update_customer(customer_id):
    """Update customer details"""
    try:
        customer = Customer.query.get(customer_id)
        if not customer:
            return jsonify({'error': 'Customer not found'}), 404

        data = request.get_json()

        if 'name' in data:
            customer.name = data['name']
        if 'email' in data:
            # Check if new email already exists for another customer
            existing = Customer.query.filter_by(email=data['email']).first()
            if existing and existing.id != customer_id:
                return jsonify({'error': 'Email already exists'}), 400
            customer.email = data['email']

        db.session.commit()
        return jsonify({'message': 'Customer updated successfully', 'customer': customer.to_dict()}), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500


@app.route('/customers/<int:customer_id>', methods=['DELETE'])
def delete_customer(customer_id):
    """Delete a customer"""
    try:
        customer = Customer.query.get(customer_id)
        if not customer:
            return jsonify({'error': 'Customer not found'}), 404

        db.session.delete(customer)
        db.session.commit()
        return jsonify({'message': 'Customer deleted successfully'}), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500


# ==================== ORDER APIs ====================

@app.route('/orders', methods=['POST'])
def create_order_with_items():
    """
    Create an order with multiple items in one request (nested serializer)

    Expected JSON format:
    {
        "customer_id": 1,
        "items": [
            {"product_name": "Laptop", "quantity": 1, "price": 50000},
            {"product_name": "Mouse", "quantity": 2, "price": 500}
        ]
    }
    """
    try:
        data = request.get_json()

        # Validate required fields
        if not data.get('customer_id'):
            return jsonify({'error': 'customer_id is required'}), 400

        if not data.get('items') or len(data['items']) == 0:
            return jsonify({'error': 'At least one item is required'}), 400

        # Check if customer exists
        customer = Customer.query.get(data['customer_id'])
        if not customer:
            return jsonify({'error': 'Customer not found'}), 404

        # Create order
        order = Order(
            customer_id=data['customer_id'],
            status='Draft'  # Default status
        )
        db.session.add(order)
        db.session.flush()  # Get order ID without committing

        # Create order items
        for item_data in data['items']:
            if not all(k in item_data for k in ('product_name', 'quantity', 'price')):
                db.session.rollback()
                return jsonify({'error': 'Each item must have product_name, quantity, and price'}), 400

            order_item = OrderItem(
                order_id=order.id,
                product_name=item_data['product_name'],
                quantity=item_data['quantity'],
                price=item_data['price']
            )
            db.session.add(order_item)

        db.session.commit()

        return jsonify({
            'message': 'Order created successfully',
            'order': order.to_dict(include_items=True)
        }), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500


@app.route('/orders', methods=['GET'])
def get_all_orders():
    """Get all orders"""
    orders = Order.query.all()
    return jsonify({'orders': [order.to_dict(include_items=True) for order in orders]}), 200


@app.route('/orders/<int:order_id>', methods=['GET'])
def get_order(order_id):
    """Get a specific order by ID"""
    order = Order.query.get(order_id)
    if not order:
        return jsonify({'error': 'Order not found'}), 404
    return jsonify({'order': order.to_dict(include_items=True)}), 200


@app.route('/orders/<int:order_id>/status', methods=['PATCH'])
def update_order_status(order_id):
    """
    Update order status with validation (Draft → Confirmed → Shipped)

    Expected JSON:
    {
        "status": "Confirmed"
    }
    """
    try:
        order = Order.query.get(order_id)
        if not order:
            return jsonify({'error': 'Order not found'}), 404

        data = request.get_json()
        new_status = data.get('status')

        if not new_status:
            return jsonify({'error': 'Status is required'}), 400

        # Define allowed status transitions
        allowed_transitions = {
            'Draft': ['Confirmed'],
            'Confirmed': ['Shipped'],
            'Shipped': []  # No further transitions allowed
        }

        current_status = order.status

        # Validate transition
        if new_status not in allowed_transitions.get(current_status, []):
            return jsonify({
                'error': f'Cannot transition from {current_status} to {new_status}. Allowed: {allowed_transitions.get(current_status, [])}'
            }), 400

        order.status = new_status
        db.session.commit()

        return jsonify({
            'message': 'Order status updated successfully',
            'order': order.to_dict(include_items=True)
        }), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500


@app.route('/orders/<int:order_id>', methods=['DELETE'])
def delete_order(order_id):
    """
    Delete an order (BONUS: Prevent deletion if status is 'Shipped')
    """
    try:
        order = Order.query.get(order_id)
        if not order:
            return jsonify({'error': 'Order not found'}), 404

        # BONUS: Prevent deletion of shipped orders
        if order.status == 'Shipped':
            return jsonify({
                'error': 'Cannot delete order with status "Shipped"'
            }), 403

        db.session.delete(order)
        db.session.commit()
        return jsonify({'message': 'Order deleted successfully'}), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500


# ==================== CUSTOMER TOTAL SPEND API ====================

@app.route('/customers/<int:customer_id>/total-spend', methods=['GET'])
def get_customer_total_spend(customer_id):
    """
    Get total spend for a customer across all their orders
    Total = SUM(quantity * price) for all items in all orders
    """
    customer = Customer.query.get(customer_id)
    if not customer:
        return jsonify({'error': 'Customer not found'}), 404

    total_spend = 0

    # Iterate through all customer orders
    for order in customer.orders:
        # Calculate total for each order
        for item in order.items:
            total_spend += item.quantity * item.price

    return jsonify({
        'customer_id': customer_id,
        'customer_name': customer.name,
        'total_spend': total_spend
    }), 200


# ==================== ORDER ITEM APIs (Optional CRUD) ====================

@app.route('/order-items/<int:item_id>', methods=['GET'])
def get_order_item(item_id):
    """Get a specific order item"""
    item = OrderItem.query.get(item_id)
    if not item:
        return jsonify({'error': 'Order item not found'}), 404
    return jsonify({'item': item.to_dict()}), 200


@app.route('/order-items/<int:item_id>', methods=['PUT'])
def update_order_item(item_id):
    """Update an order item"""
    try:
        item = OrderItem.query.get(item_id)
        if not item:
            return jsonify({'error': 'Order item not found'}), 404

        data = request.get_json()

        if 'product_name' in data:
            item.product_name = data['product_name']
        if 'quantity' in data:
            item.quantity = data['quantity']
        if 'price' in data:
            item.price = data['price']

        db.session.commit()
        return jsonify({'message': 'Order item updated successfully', 'item': item.to_dict()}), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500


@app.route('/order-items/<int:item_id>', methods=['DELETE'])
def delete_order_item(item_id):
    """Delete an order item"""
    try:
        item = OrderItem.query.get(item_id)
        if not item:
            return jsonify({'error': 'Order item not found'}), 404

        db.session.delete(item)
        db.session.commit()
        return jsonify({'message': 'Order item deleted successfully'}), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500


if __name__ == '__main__':
    app.run(debug=True, port=5000)
