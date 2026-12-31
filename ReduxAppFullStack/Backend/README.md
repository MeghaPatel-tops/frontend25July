# Product Management REST API (Django + DRF + SQLite)

A simple Product CRUD REST API built with Django, Django REST Framework (DRF), and SQLite.

## Setup

```bash
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

The API will be available at `http://127.0.0.1:8000/api/products/`.

## Endpoints

| Operation | Method | URL |
| :--- | :--- | :--- |
| Create Product | `POST` | `/api/products/` |
| List All Products | `GET` | `/api/products/` |
| Get Single Product | `GET` | `/api/products/{id}/` |
| Update Product (Full) | `PUT` | `/api/products/{id}/` |
| Update Product (Partial) | `PATCH` | `/api/products/{id}/` |
| Delete Product | `DELETE` | `/api/products/{id}/` |

## Example Requests

### Create Product
```bash
curl -X POST http://127.0.0.1:8000/api/products/ \
  -H "Content-Type: application/json" \
  -d '{"name": "Wireless Mouse", "description": "Ergonomic optical mouse", "price": "29.99", "stock": 50, "category": "Electronics"}'
```

### List All Products
```bash
curl http://127.0.0.1:8000/api/products/
```

### Get Single Product
```bash
curl http://127.0.0.1:8000/api/products/1/
```

### Update Product (PUT / PATCH)
```bash
curl -X PATCH http://127.0.0.1:8000/api/products/1/ \
  -H "Content-Type: application/json" \
  -d '{"price": "24.99", "stock": 40}'
```

### Delete Product
```bash
curl -X DELETE http://127.0.0.1:8000/api/products/1/
```

## Run Tests

```bash
python manage.py test
```
