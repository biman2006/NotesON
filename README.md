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
The project focuses on implementing practical backend development concepts, including authentication, authorization, database relationships, CRUD operations, input validation, database migrations, and automated testing.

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

### Backend Libraries

- **Passlib / Argon2:** Password hashing, if this is the library used in your implementation.
- **Python-JOSE or PyJWT:** JWT creation and verification, depending on your actual implementation.
- **Uvicorn:** Running the FastAPI application as an ASGI server.
