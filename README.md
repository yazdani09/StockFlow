# StockFlow - Inventory Management System

StockFlow is a Django-based inventory management system designed to manage products, categories, suppliers, and stock movements. It includes user authentication, role-based permissions, and REST APIs secured with JWT authentication.

## Technology Stack

- **Language:** Python
- **Backend Framework:** Django
- **REST API:** Django REST Framework (DRF)
- **Authentication:** Django Session Authentication and JWT (Simple JWT)
- **Authorization:** Django Groups, Permissions, and Custom DRF Permissions
- **Database:** SQLite
- **Frontend:** Django Templates, HTML, CSS
- **Version Control:** Git and GitHub

## Features

### 1. Product Management
- Create, view, update, and delete products.
- Organize products into categories.
- Search and filter products.
- Sort products based on available fields.
- Display low-stock and out-of-stock indicators.

### 2. Inventory Management
- Track product stock quantities.
- Adjust stock levels.
- Maintain stock movement history.
- Prevent invalid stock deductions.
- Use database transactions for stock operations.

### 3. Supplier Management
- Manage supplier information.
- Associate suppliers with products.
- Prevent duplicate product-supplier associations.

### 4. Authentication and Authorization
- User registration, login, and logout.
- Role-based access using Django Groups and Permissions.
- Custom DRF permission classes.
- Object-level permission checks.
- JWT access and refresh tokens.
- Refresh token rotation and blacklisting.
- Custom JWT authentication with session validation.

## Installation and Setup

### 1. Clone the Repository

```bash
git clone https://github.com/yazdani09/StockFlow.git
cd StockFlow
```

### 2. Create a Virtual Environment

```bash
python -m venv venv
```

Activate it on Windows:

```bash
venv\Scripts\activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure Environment Variables

Create a `.env` file in the project root directory:

```env
DJANGO_SECRET_KEY=your-secret-key
```

Generate a new Django secret key and use it as the value.

**Important:** Never commit your `.env` file or expose your secret key publicly.

### 5. Apply Database Migrations

```bash
python manage.py migrate
```

### 6. Create a Superuser

```bash
python manage.py createsuperuser
```

### 7. Run the Development Server

```bash
python manage.py runserver
```

Open the application at:

`http://127.0.0.1:8000/`

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/api/products/` | Retrieve products |
| POST | `/api/products/` | Create a product |
| GET | `/api/products/{id}/` | Retrieve a product |
| PUT | `/api/products/{id}/` | Update a product |
| PATCH | `/api/products/{id}/` | Partially update a product |
| DELETE | `/api/products/{id}/` | Delete a product |
| POST | `/api/token/` | Obtain JWT access and refresh tokens |
| POST | `/api/token/refresh/` | Refresh JWT tokens |

### JWT Authorization

For protected API endpoints, include the access token in the request header:

```http
Authorization: Bearer <your-access-token>
```

## Project Structure

```text
StockFlow/
|-- accounts/
|-- catalog/
|-- config/
|-- inventory/
|-- suppliers/
|-- static/
|   `-- css/
|-- templates/
|-- manage.py
|-- requirements.txt
|-- README.md
`-- .gitignore
```

## Security Implementation

- Sensitive configuration is stored in environment variables.
- `.env` files and local database files are excluded from Git.
- Django authentication and permission systems control access.
- Custom DRF permissions handle API authorization.
- JWT refresh token rotation and blacklisting help manage token security.
- Custom session validation supports individual session revocation.

## Future Improvements

- Add automated tests using Django and DRF testing tools.
- Migrate from SQLite to PostgreSQL.
- Add API documentation using Swagger or OpenAPI.
- Deploy the application to a production environment.

## Author

**StockFlow** - A practical Django inventory management project focused on backend development, authentication, authorization, and REST API design.
