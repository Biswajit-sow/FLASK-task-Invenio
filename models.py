from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

db = SQLAlchemy()

class Customer(db.Model):
    """Customer model - stores customer information"""
    __tablename__ = 'customers'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)

    # Relationship: one customer can have multiple orders
    orders = db.relationship('Order', backref='customer', lazy=True, cascade='all, delete-orphan')

    def to_dict(self):
        """Convert model to dictionary for JSON response"""
        return {
            'id': self.id,
            'name': self.name,
            'email': self.email
        }


class Order(db.Model):
    """Order model - stores order information"""
    __tablename__ = 'orders'

    id = db.Column(db.Integer, primary_key=True)
    customer_id = db.Column(db.Integer, db.ForeignKey('customers.id'), nullable=False)
    date = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    status = db.Column(db.String(20), default='Draft', nullable=False)  # Draft, Confirmed, Shipped

    # Relationship: one order can have multiple order items
    items = db.relationship('OrderItem', backref='order', lazy=True, cascade='all, delete-orphan')

    def to_dict(self, include_items=False):
        """Convert model to dictionary for JSON response"""
        result = {
            'id': self.id,
            'customer_id': self.customer_id,
            'date': self.date.isoformat(),
            'status': self.status
        }
        if include_items:
            result['items'] = [item.to_dict() for item in self.items]
        return result


class OrderItem(db.Model):
    """OrderItem model - stores individual items in an order"""
    __tablename__ = 'order_items'

    id = db.Column(db.Integer, primary_key=True)
    order_id = db.Column(db.Integer, db.ForeignKey('orders.id'), nullable=False)
    product_name = db.Column(db.String(200), nullable=False)
    quantity = db.Column(db.Integer, nullable=False)
    price = db.Column(db.Float, nullable=False)

    def to_dict(self):
        """Convert model to dictionary for JSON response"""
        return {
            'id': self.id,
            'order_id': self.order_id,
            'product_name': self.product_name,
            'quantity': self.quantity,
            'price': self.price
        }
