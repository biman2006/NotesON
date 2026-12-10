























=======
# NotesON 📝

**NotesON** is a full-stack note-taking web application built with FastAPI, SQLite, SQLAlchemy, and JavaScript.

It allows users to securely register and log in, create and manage personal notes, and organize their information through a simple and interactive interface.

The application uses JWT-based authentication to protect user-specific resources and ensure that users can access only their own notes.

### Built With
- **Backend:** Python, FastAPI
- **Frontend:** HTML, CSS, JavaScript
- **Database:** SQLite
- **ORM:** SQLAlchemy
- **Authentication:** JWT
- **Database Migrations:** Alembic
- **Testing:** Pytest

## 📖 Project Overview

NotesON is designed to provide users with a simple and secure platform for managing their personal notes.

Users can create an account, authenticate themselves, and manage their notes through an interactive web interface. Each user's notes are associated with their account, ensuring that personal data remains isolated from other users.

The application follows a client-server architecture, where the frontend communicates with the FastAPI backend through RESTful APIs. SQLAlchemy handles database operations, while JWT authentication protects endpoints that require an authenticated user.

The project focuses on implementing practical backend development concepts, including authentication, authorization, database relationships, CRUD operations, input validation, database migrations, and automated testing.


## ✨ Key Features

### 🔐 User Authentication
- User registration and login.
- JWT-based authentication.
- Password hashing for secure credential storage.
- Protected API endpoints.
- User-specific data access.

### 📝 Note Management
- Create new notes.
- View and retrieve saved notes.
- Update existing notes.
- Delete notes.
- Mark notes as completed or pending.

### 🔍 Search and Filtering
- Search notes by title.
- Filter notes based on completion status.

### 📂 Category Management
- Organize notes using predefined categories.
- Associate notes with their respective categories.

### ⚙️ Backend and Database
- RESTful API development using FastAPI.
- Database operations using SQLAlchemy ORM.
- Database schema management using Alembic migrations.
- Input validation using Pydantic.

### 🧪 Testing
- Automated API testing using Pytest.
- Authentication and authorization testing.
- Validation of CRUD operations and user data isolation.


## 🛠️ Technology Stack

| Technology | Purpose |
|---|---|
| **Python** | Main programming language for backend development. |
| **FastAPI** | Building RESTful APIs and handling backend logic. |
| **HTML5** | Structuring the frontend interface. |
| **CSS3** | Styling and designing the user interface. |
| **JavaScript** | Handling frontend interactions and API communication. |
| **SQLite** | Storing users, notes, and category data. |
| **SQLAlchemy** | ORM for interacting with the database. |
| **Pydantic** | Request validation and data serialization. |
| **JWT** | Authenticating users and protecting API endpoints. |
| **Alembic** | Managing database schema migrations. |
| **Pytest** | Writing and running automated tests. |
| **Git & GitHub** | Version control and source code hosting. |


## 🏗️ Application Architecture
The following diagram illustrates how the frontend, backend, and database interact.
![NotesON Architecture](./docs/architecture.png)


# How the application works
1. The user interacts with the frontend.
2. JavaScript sends HTTP requests to FastAPI.
3. For protected operations, the frontend includes a JWT access token in the Authorization header.
4. FastAPI validates the token and identifies the current user.
5. SQLAlchemy performs the required database operations.
6. FastAPI returns a JSON response to the frontend.

### Project Structure

```text
NotesON/
│
├── backend/
│   ├── core/
│   │   └── security.py
│   │
│   ├── migrations/
│   │   ├── versions/
│   │   ├── env.py
│   │   └── script.py.mako
│   │
│   ├── models/
│   │   ├── Note.py
│   │   ├── Users.py
│   │   ├── category.py
│   │   └── __init__.py
│   │
│   ├── tests/
│   │   ├── test_basic.py
│   │   └── test_main.py
│   │
│   ├── database.py
│   ├── main.py
│   ├── schemas.py
│   └── __init__.py
│
├── frontend/
│   ├── api.js
│   ├── index.html
│   ├── script.js
│   └── style.css
│
├── .env.example
├── .gitignore
├── alembic.ini
├── requirements.txt
├── seed_categories.py
├── test_auth_schema.py
└── test_auth_security.py
```

### Directory and File Description

| Directory / File | Description |
|---|---|
| `backend/core/` | Contains authentication and security-related logic. |
| `backend/migrations/` | Contains Alembic database migration scripts. |
| `backend/models/` | Defines SQLAlchemy database models. |
| `backend/tests/` | Contains backend API tests. |
| `backend/database.py` | Database connection and session configuration. |
| `backend/main.py` | FastAPI application and API endpoints. |
| `backend/schemas.py` | Pydantic request and response schemas. |
| `frontend/` | Contains the HTML, CSS and JavaScript frontend. |
| `frontend/api.js` | Handles communication with backend APIs. |
| `frontend/script.js` | Handles frontend functionality and interactions. |
| `alembic.ini` | Alembic configuration. |
| `requirements.txt` | Python project dependencies. |
| `seed_categories.py` | Script for initializing predefined categories. |
| `.env.example` | Example environment variable configuration. |

## 🚀 Installation and Local Setup

### Prerequisites 

Before running NotesON, make sure you have installed:

- Python 3.10 or above
- Git
- A code editor (VS Code recommended)
- Web browser

### 1. Clone the Repository

git clone https://github.com/biman2006/NotesON.git

cd NotesON

### 2. Create a Virtual Environment

python -m venv venv

### Activate it on Windows

venv\Scripts\activate

## Activate it on Linux/macOS

source venv/bin/activate

### 3. Install Dependencies

pip install -r requirements.txt

### 4. Configure Environment Variables

Create a `.env` file in the project root directory.

Add the following variable:

JWT_SECRET_KEY=your_generated_secret_key


### 5. Apply Database Migrations

alembic upgrade head

### 6. Run the application

you need two terminals

- Terminal1- Start FastAPI backend
  ```text
   uvicorn backend.main:app --reload
   ```
- Terminal2- Staet frontend
```text
python -m http.server 5500 --bind 127.0.0.1 --directory frontend
```

## 📡 API Documentation

NotesON provides RESTful APIs built with FastAPI for authentication, note management, searching, and category management.

### API Base URL

```text
http://127.0.0.1:8000
```

### Available Endpoints

| Method | Endpoint | Description | Authentication |
|---|---|---|---|
| GET | `/` | Check API health | No |
| POST | `/auth/register` | Register a new user | No |
| POST | `/auth/login` | Authenticate an existing user | No |
| POST | `/notes` | Create a new note | Required |
| GET | `/notes` | Retrieve notes | Required |
| PUT | `/notes/{note_id}` | Update an existing note | Required |
| PATCH | `/notes/{note_id}` | Partially update a note | Required |
| DELETE | `/notes/{note_id}` | Delete a note | Required |
| GET | `/search/{note_title}` | Search notes by title | Required |
| POST | `/categories` | Create or retrieve a category | No |

### API Testing

You can explore and test all available API endpoints using the interactive Swagger UI documentation.

```text
http://127.0.0.1:8000/docs
```

### Interactive API Documentation

NotesON uses FastAPI's Swagger UI to provide interactive API documentation.

![NotesON API Documentation](./docs/api_design.png)



For local API testing, visit:

http://127.0.0.1:8000/docs


## Application Demo

### 1.Login Page

![NotesON API Documentation](./docs/login.png)

### 2.Registration Page
![NotesON API Documentation](./docs/registration.png)

### 3. Dashboard Page
![NotesON API Documentation](./docs/dashboard.png)




### 3. Future Improvements

Possible improvements:

- Password reset functionality.
- Email verification.
- Rich-text note editor.
- Note sharing and collaboration.
- Docker-based deployment.


### 4. Author

```markdown
## Author

**Biman Adhikary**

- GitHub: https://github.com/biman2006



