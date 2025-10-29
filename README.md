# Flask CRUD API - Order Management System

## 📋 Problem Statement

Create a Flask application to build CRUD APIs for the following models:
- **Customer** (id, name, email)
- **Order** (id, customer_id [FK], date, status)
- **OrderItem** (id, order_id [FK], product_name, quantity, price)

### Required Tasks:
1. ✅ API to create an order with multiple items in one request (nested serializer)
2. ✅ API to get the customer's total spend
3. ✅ API to update order status (Draft → Confirmed → Shipped)
4. ✅ **BONUS:** Prevent deletion of an order if it's already "Shipped"

---

## 🎯 Features Implemented

✅ **Customer Management** - Full CRUD operations for customers  
✅ **Order with Multiple Items** - Create orders with nested items in one request  
✅ **Customer Total Spend** - Calculate total spending across all orders  
✅ **Order Status Workflow** - Enforce status transitions (Draft → Confirmed → Shipped)  
✅ **Protected Deletion** - Prevent deletion of shipped orders  
✅ **SQLite Database** - Lightweight database for easy setup  

---

## 📁 Project Structure

```
flask-order-api/
│
├── app.py                      # Main Flask application with all API endpoints
├── models.py                   # Database models (Customer, Order, OrderItem)
├── requirements.txt            # Python dependencies
├── README.md                   # Project documentation (this file)
├── postman_collection.json     # Postman collection for testing
├── CODE_EXPLANATION.txt        # Detailed code explanation
└── orders.db                   # SQLite database (auto-created on first run)
```

---

## 🚀 Installation & Setup

### 1. Extract the ZIP file
```bash
unzip flask-order-api.zip
cd flask-order-api
```

### 2. Create a virtual environment (recommended)
```bash
python -m venv venv
```

### 3. Activate virtual environment

**Windows:**
```bash
venv\Scripts\activate
```

**Mac/Linux:**
```bash
source venv/bin/activate
```

### 4. Install dependencies
```bash
pip install -r requirements.txt
```

### 5. Run the application
```bash
python app.py
```

The server will start at `http://127.0.0.1:5000/`

---

## 📚 API Endpoints Reference

### **Customer APIs**

| Method | Endpoint | Description | Request Body |
|--------|----------|-------------|--------------|
| POST | `/customers` | Create a new customer | `{"name": "...", "email": "..."}` |
| GET | `/customers` | Get all customers | - |
| GET | `/customers/<id>` | Get customer by ID | - |
| PUT | `/customers/<id>` | Update customer | `{"name": "...", "email": "..."}` |
| DELETE | `/customers/<id>` | Delete customer | - |
| GET | `/customers/<id>/total-spend` | Get customer's total spend ⭐ | - |

### **Order APIs**

| Method | Endpoint | Description | Request Body |
|--------|----------|-------------|--------------|
| POST | `/orders` | Create order with items (nested) ⭐ | See below |
| GET | `/orders` | Get all orders | - |
| GET | `/orders/<id>` | Get order by ID | - |
| PATCH | `/orders/<id>/status` | Update order status ⭐ | `{"status": "Confirmed"}` |
| DELETE | `/orders/<id>` | Delete order (blocked if Shipped) ⭐ | - |

### **Order Item APIs**

| Method | Endpoint | Description | Request Body |
|--------|----------|-------------|--------------|
| GET | `/order-items/<id>` | Get order item by ID | - |
| PUT | `/order-items/<id>` | Update order item | `{"product_name": "...", "quantity": ..., "price": ...}` |
| DELETE | `/order-items/<id>` | Delete order item | - |

---

## 💻 Sample API Usage

### 1. Create a Customer
```bash
POST http://127.0.0.1:5000/customers
Content-Type: application/json

{
  "name": "John Doe",
  "email": "john@example.com"
}
```

**Response:**
```json
{
  "message": "Customer created successfully",
  "customer": {
    "id": 1,
    "name": "John Doe",
    "email": "john@example.com"
  }
}
```

---

### 2. Create Order with Multiple Items (Nested) ⭐

This is the **main requirement** - creating an order with multiple items in one request.

```bash
POST http://127.0.0.1:5000/orders
Content-Type: application/json

{
  "customer_id": 1,
  "items": [
    {
      "product_name": "Laptop",
      "quantity": 1,
      "price": 50000
    },
    {
      "product_name": "Mouse",
      "quantity": 2,
      "price": 500
    },
    {
      "product_name": "Keyboard",
      "quantity": 1,
      "price": 2000
    }
  ]
}
```

**Response:**
```json
{
  "message": "Order created successfully",
  "order": {
    "id": 1,
    "customer_id": 1,
    "date": "2025-10-28T12:00:00",
    "status": "Draft",
    "items": [
      {"id": 1, "order_id": 1, "product_name": "Laptop", "quantity": 1, "price": 50000},
      {"id": 2, "order_id": 1, "product_name": "Mouse", "quantity": 2, "price": 500},
      {"id": 3, "order_id": 1, "product_name": "Keyboard", "quantity": 1, "price": 2000}
    ]
  }
}
```

**How it works:**
- Creates the Order first with status = "Draft"
- Creates all OrderItems linked to that order
- Everything happens in ONE database transaction
- Uses `db.session.flush()` to get order ID before creating items

---

### 3. Get Customer Total Spend ⭐

```bash
GET http://127.0.0.1:5000/customers/1/total-spend
```

**Response:**
```json
{
  "customer_id": 1,
  "customer_name": "John Doe",
  "total_spend": 53000
}
```

**Calculation:**
- Laptop: 1 × 50000 = 50000
- Mouse: 2 × 500 = 1000
- Keyboard: 1 × 2000 = 2000
- **Total = 53000**

---

### 4. Update Order Status (Draft → Confirmed → Shipped) ⭐

**Step 1: Draft → Confirmed**
```bash
PATCH http://127.0.0.1:5000/orders/1/status
Content-Type: application/json

{
  "status": "Confirmed"
}
```

**Response:**
```json
{
  "message": "Order status updated successfully",
  "order": {
    "id": 1,
    "customer_id": 1,
    "status": "Confirmed",
    ...
  }
}
```

**Step 2: Confirmed → Shipped**
```bash
PATCH http://127.0.0.1:5000/orders/1/status
Content-Type: application/json

{
  "status": "Shipped"
}
```

**❌ Invalid Transition (Draft → Shipped directly):**
```bash
PATCH http://127.0.0.1:5000/orders/1/status
Content-Type: application/json

{
  "status": "Shipped"
}
```

**Response (Error):**
```json
{
  "error": "Cannot transition from Draft to Shipped. Allowed: ['Confirmed']"
}
```

---

### 5. Delete Order (BONUS: Shipped Protection) ⭐

**Attempt to delete a Shipped order:**
```bash
DELETE http://127.0.0.1:5000/orders/1
```

**Response (403 Forbidden):**
```json
{
  "error": "Cannot delete order with status "Shipped""
}
```

**Delete a Draft/Confirmed order (Success):**
```bash
DELETE http://127.0.0.1:5000/orders/2
```

**Response:**
```json
{
  "message": "Order deleted successfully"
}
```

---

## 🔒 Business Logic

### Order Status Transitions
- **Draft → Confirmed** ✅ Allowed
- **Confirmed → Shipped** ✅ Allowed
- **Shipped → (No changes)** ❌ Final state
- **Draft → Shipped** ❌ NOT Allowed (must go through Confirmed)

### Deletion Rules
- Orders with status **"Shipped"** cannot be deleted → Returns **403 Forbidden**
- Orders with status **"Draft"** or **"Confirmed"** can be deleted → Returns **200 OK**

---

## 🧪 Testing with Postman

### Import Collection
1. Open Postman
2. Click **Import** → Choose `postman_collection.json`
3. You'll see 3 folders:
   - **Customers** (6 endpoints)
   - **Orders** (7 endpoints)
   - **Order Items** (4 endpoints)

### Test Workflow
1. **Create Customer** → POST `/customers`
2. **Create Order with Items** → POST `/orders` (nested)
3. **Get Total Spend** → GET `/customers/1/total-spend`
4. **Update to Confirmed** → PATCH `/orders/1/status`
5. **Update to Shipped** → PATCH `/orders/1/status`
6. **Try to Delete** → DELETE `/orders/1` (should FAIL with 403)
7. **Create New Order** → POST `/orders`
8. **Delete Draft Order** → DELETE `/orders/2` (should SUCCESS)

---

## 🗄️ Database Schema

### Customer Table
```sql
CREATE TABLE customers (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name VARCHAR(100) NOT NULL,
    email VARCHAR(120) UNIQUE NOT NULL
);
```

### Order Table
```sql
CREATE TABLE orders (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    customer_id INTEGER NOT NULL,
    date DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    status VARCHAR(20) NOT NULL DEFAULT 'Draft',
    FOREIGN KEY (customer_id) REFERENCES customers(id)
);
```

### OrderItem Table
```sql
CREATE TABLE order_items (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    order_id INTEGER NOT NULL,
    product_name VARCHAR(200) NOT NULL,
    quantity INTEGER NOT NULL,
    price FLOAT NOT NULL,
    FOREIGN KEY (order_id) REFERENCES orders(id)
);
```

### Relationships
```
Customer (1) ──→ Order (Many) ──→ OrderItem (Many)
```

- One Customer can have many Orders
- One Order can have many OrderItems
- Cascade delete: Deleting Customer deletes all Orders and OrderItems

---

## 🔧 Technical Details

### Key Code Components

**1. Nested Order Creation (app.py)**
```python
# Create order
order = Order(customer_id=data['customer_id'], status='Draft')
db.session.add(order)
db.session.flush()  # Get order.id without committing

# Create all items using that order.id
for item_data in data['items']:
    order_item = OrderItem(
        order_id=order.id,  # Use the flushed ID
        product_name=item_data['product_name'],
        quantity=item_data['quantity'],
        price=item_data['price']
    )
    db.session.add(order_item)

db.session.commit()  # Single commit for everything
```

**2. Status Transition Validation (app.py)**
```python
allowed_transitions = {
    'Draft': ['Confirmed'],
    'Confirmed': ['Shipped'],
    'Shipped': []
}

if new_status not in allowed_transitions.get(current_status, []):
    return jsonify({'error': f'Cannot transition...'}), 400
```

**3. Total Spend Calculation (app.py)**
```python
total_spend = 0
for order in customer.orders:
    for item in order.items:
        total_spend += item.quantity * item.price
```

**4. Shipped Order Protection (app.py)**
```python
if order.status == 'Shipped':
    return jsonify({'error': 'Cannot delete...'}), 403
```

---

## 📝 Code Explanation

For a **detailed line-by-line explanation** of all code, please refer to:
👉 **CODE_EXPLANATION.txt**

This file contains:
- Complete breakdown of each file
- Explanation of key technical concepts
- Database relationship details
- Business logic implementation
- Testing workflow

---

## ✅ Requirements Checklist

- ✅ Customer CRUD APIs
- ✅ Order CRUD APIs
- ✅ OrderItem CRUD APIs
- ✅ **Task 1:** Create order with multiple items (nested serializer)
- ✅ **Task 2:** Get customer's total spend
- ✅ **Task 3:** Update order status (Draft → Confirmed → Shipped)
- ✅ **BONUS:** Prevent deletion of shipped orders
- ✅ SQLite database
- ✅ Postman collection included
- ✅ Complete documentation

---

## 🐛 Error Handling

All endpoints include proper error handling:
- **400 Bad Request** - Validation errors, missing fields
- **403 Forbidden** - Business logic violations (e.g., deleting shipped order)
- **404 Not Found** - Resource doesn't exist
- **500 Internal Server Error** - Database errors (with rollback)

---

## 📞 Support

For any issues or questions:
1. Check **CODE_EXPLANATION.txt** for detailed explanations
2. Test with the Postman collection
3. Verify all dependencies are installed correctly

---

## 👨‍💻 Development Notes

- Python version: 3.7+
- Flask version: 2.3.3
- Database: SQLite (file-based, no setup needed)
- ORM: Flask-SQLAlchemy 3.0.5

---

## 🎓 Learning Outcomes

This project demonstrates:
1. **REST API Design** - Proper HTTP methods and status codes
2. **Database Relationships** - Foreign keys, one-to-many relationships
3. **Nested Serialization** - Creating parent and child records in one request
4. **Business Logic** - State machines, validation rules
5. **Data Aggregation** - Calculating totals across multiple tables
6. **Error Handling** - Try-except blocks, database rollbacks
7. **API Documentation** - README and Postman collections

---

**Project completed in under 4 hours as required! 🚀**

*Developed as part of Flask CRUD API assignment*
