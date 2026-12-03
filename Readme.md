
# Ticket Management System

A simple Ticket Management REST API built using Django and PostgreSQL.

This project allows users to create and manage support tickets. Users can register, log in, create tickets, view tickets, update them, assign tickets to users, and delete tickets.

The API uses JSON for sending and receiving data. It also includes authentication, permissions, filtering, searching, sorting, pagination, and automated tests.

This project was built as part of my Django and Python onboarding practice to understand how backend APIs work in a real-world application.

---

## 1. Project Overview

In many applications, users report problems or issues that need to be resolved.

For example:
- A user cannot log in.
- A payment is failing.
- A page is not loading.
- A feature is not working correctly.

A ticket management system helps organize these issues.

Each ticket contains information such as:
- Title: A short description of the issue.
- Description: More details about the problem.
- Status: The current state of the ticket.
- Priority: How important the issue is.
- Created by: The user who created the ticket.
- Assigned to: The user responsible for handling it.
- Created at: When the ticket was created.
- Updated at: When the ticket was last updated.

---

## 2. Technologies Used

| Technology | Purpose |
|---|---|
| Python | Main programming language |
| Django | Backend web framework |
| Django ORM | Database operations |
| PostgreSQL | Relational database |
| Django Authentication | User registration and login |
| JSON | API request and response format |
| Django Forms | Input validation |
| Django TestCase | Automated testing |
| Git | Version control |

---

## 3. Features

### User Authentication

Users can:
- Register with a username, email, and password.
- Log in using their credentials.
- Log out.
- View their own profile.
- Access protected API endpoints after authentication.

Authentication uses Django's session-based authentication.

### Ticket Management (CRUD)

The API supports all four CRUD operations.

**Create:** Users can create new tickets.

**Read:** Users can view all tickets or retrieve a particular ticket.

**Update:** Users can update existing tickets. Both PUT and PATCH are supported.

**Delete:** Users can delete tickets.

### Filtering

Tickets can be filtered using:
- Status
- Priority
- Assigned user

Example:

GET /tickets/api/tickets/?status=open

### Searching

Users can search tickets using:
- Ticket title
- Ticket description
- Creator's username

Example:

GET /tickets/api/tickets/?search=login

### Sorting

Tickets can be sorted using:
- Created date
- Updated date
- Title

Example:

GET /tickets/api/tickets/?ordering=-created_at

The minus sign means descending order.

### Pagination

The API supports pagination so that all tickets do not need to be returned in a single response.

Example:

GET /tickets/api/tickets/?page=1&page_size=5

This returns the first five tickets.

---

## 4. Project Structure

```text
ticket_project/
│
├── ticket_project/
│   ├── settings.py
│   ├── urls.py
│   └── wsgi.py
│
├── tickets/
│   ├── migrations/
│   ├── models.py
│   ├── views.py
│   ├── forms.py
│   ├── decorators.py
│   ├── urls.py
│   ├── admin.py
│   └── tests.py
│
├── authuser/
│   ├── migrations/
│   ├── views.py
│   ├── urls.py
│   └── tests.py
│
├── manage.py
└── README.md
```

---

## 5. Database Setup

This project uses PostgreSQL as its database.

First, create a PostgreSQL database and a database user.

Example:

```sql
CREATE USER ticketuser WITH PASSWORD 'your-password';

CREATE DATABASE ticketdb OWNER ticketuser;

ALTER USER ticketuser CREATEDB;
```

Configure the database connection in `settings.py`.

Example:

```python
DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.postgresql",
        "NAME": "ticketdb",
        "USER": "ticketuser",
        "PASSWORD": "your-password",
        "HOST": "localhost",
        "PORT": "5432",
    }
}
```


Install the PostgreSQL driver:

```bash
pip install psycopg
```

Apply migrations:

```bash
python manage.py makemigrations
python manage.py migrate
```

---

## 6. Installation and Running the Project

### Step 1: Clone the repository

```bash
git clone <your-repository-url>
```

### Step 2: Open the project directory

```bash
cd ticket_management_system/ticket_project
```

### Step 3: Create a virtual environment

```bash
python -m venv venv
```

Activate it on Ubuntu:

```bash
source venv/bin/activate
```

### Step 4: Install dependencies

```bash
pip install django psycopg
```

### Step 5: Apply database migrations

```bash
python manage.py migrate
```

### Step 6: Create an admin user (optional)

```bash
python manage.py createsuperuser
```

### Step 7: Start the development server

```bash
python manage.py runserver
```

The application will be available at:

http://127.0.0.1:8000/

---

## 7. API Endpoints

### Authentication APIs

Base URL: `/auth/`

| Method | Endpoint | Description |
|---|---|---|
| GET | `/auth/csrf/` | Get CSRF cookie |
| POST | `/auth/register/` | Register a new user |
| POST | `/auth/login/` | Log in |
| POST | `/auth/logout/` | Log out |
| GET | `/auth/me/` | Get logged-in user details |

### Ticket APIs

Base URL: `/tickets/api/tickets/`

| Method | Endpoint | Description |
|---|---|---|
| GET | `/tickets/api/tickets/` | Get all tickets |
| POST | `/tickets/api/tickets/` | Create a ticket |
| GET | `/tickets/api/tickets/1/` | Get ticket by ID |
| PUT | `/tickets/api/tickets/1/` | Update a ticket |
| PATCH | `/tickets/api/tickets/1/` | Partially update a ticket |
| DELETE | `/tickets/api/tickets/1/` | Delete a ticket |

Note: Replace `1` with the actual ticket ID.

---

## 8. Example API Requests

### Register a User

POST `/auth/register/`

Request body:

```json
{
    "username": "sudha",
    "email": "sudha@example.com",
    "password": "StrongPassword@123"
}
```

### Login

POST `/auth/login/`

Request body:

```json
{
    "username": "sudha",
    "password": "StrongPassword@123"
}
```

After successful login, Django creates an authenticated session.

### Create a Ticket

POST `/tickets/api/tickets/`

Request body:

```json
{
    "title": "Login page not working",
    "description": "Users are unable to log in.",
    "status": "open",
    "priority": "high"
}
```

The logged-in user is automatically assigned as the ticket creator.

### Update a Ticket

PATCH `/tickets/api/tickets/1/`

Request body:

```json
{
    "status": "in_progress"
}
```

Only the provided field is updated.

### Delete a Ticket

DELETE `/tickets/api/tickets/1/`

A successful deletion returns HTTP 204 No Content.

---

## 9. Authentication and Permissions

The project uses Django's built-in authentication system.

Users must log in before accessing ticket APIs.

The login endpoint creates a session, and the browser or API client stores the session cookie.

The project also uses a custom decorator called `login_required_json`.

It checks whether the user is authenticated before allowing access to protected views.

### Ticket Permissions

- The user who created a ticket can update or delete it.
- Other users cannot modify someone else's ticket by default.
- Users with the appropriate Django permissions can also modify or delete tickets.

CSRF protection is used for session-based authentication. Clients must send a valid CSRF token with unsafe requests.

---

## 10. Input Validation and Error Handling

The project validates incoming JSON data before saving it.

Some validations include:

- Checking whether the request contains valid JSON.
- Checking whether the required fields are provided.
- Validating ticket title length.
- Validating password strength.
- Checking whether a username already exists.
- Validating allowed ordering fields.

Invalid requests return appropriate error messages instead of saving incorrect data.

---

## 11. Automated Testing

The project uses Django's built-in `TestCase` framework.

Tests are written for both the `tickets` and `authuser` applications.

### Ticket API Tests

- Creating tickets.
- Listing tickets.
- Retrieving individual tickets.
- Updating tickets.
- Deleting tickets.
- Searching and filtering.
- Sorting and pagination.
- Authentication checks.
- Permission checks.
- Invalid request handling.

### Authentication Tests

- User registration.
- Duplicate username validation.
- Password validation.
- Login with valid credentials.
- Login with invalid credentials.
- Logout.
- Accessing the current user's profile.
- CSRF cookie endpoint.

### Run all tests

```bash
python manage.py test
```

Run only ticket tests:

```bash
python manage.py test tickets
```

Run only authentication tests:

```bash
python manage.py test authuser
```

Django creates a separate test database while running tests. The tests do not use your normal development database for their test records.

---

## 12. HTTP Status Codes

The API uses standard HTTP status codes to communicate the result of each request.

| Status Code | Meaning | When it is used |
|---|---|---|
| 200 | OK | Request completed successfully |
| 201 | Created | A new ticket or user was created |
| 204 | No Content | Ticket deleted or user logged out |
| 400 | Bad Request | Invalid JSON or invalid input |
| 401 | Unauthorized | User is not authenticated |
| 403 | Forbidden | User does not have permission |
| 404 | Not Found | Requested ticket or page does not exist |
| 405 | Method Not Allowed | HTTP method is not supported |

---

## 13. What is Idempotency?

An operation is called idempotent if performing the same operation multiple times produces the same final result as performing it once.

Examples:

**GET:** Reading a ticket multiple times does not change the ticket.

**PUT:** Replacing a ticket with the same data multiple times produces the same final state.

**DELETE:** Deleting a ticket once removes it. Repeating the deletion does not change the final state, even though the second request may return 404.

**POST:** Creating a ticket multiple times normally creates multiple tickets, so POST is not idempotent by default.

**PATCH:** It depends on the operation. Setting a status to `closed` repeatedly is idempotent, but incrementing a value is not.

---

## 14. Future Improvements

Some features that can be added later:

- Role-based access control.
- Ticket comments and activity history.
- Email notifications.
- Ticket attachments.
- More advanced filtering.
- API documentation using Swagger.
- Rate limiting.
- Docker support.
- Deployment to a cloud platform.

---

## 15. Learning Outcomes

Through this project, I practised:

- Building JSON-based APIs using Django.
- Understanding Django models and ORM.
- Connecting Django with PostgreSQL.
- Implementing CRUD operations.
- Working with session-based authentication.
- Creating custom authentication decorators.
- Implementing filtering, searching and pagination.
- Validating incoming JSON data.
- Handling HTTP status codes.
- Understanding permissions and CSRF protection.
- Writing automated tests using Django TestCase.
- Documenting a backend project using README.

---

## Author

Sudha Chandran