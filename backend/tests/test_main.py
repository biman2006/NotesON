
from backend.models.category import Category
from fastapi.testclient import TestClient
from backend.main import app
import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool
from backend.database import Base, get_db
from backend.models.Users import User
from backend.core.security import verify_password


SQLALCHEMY_DATABASE_URL = "sqlite://"

test_engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool
)

TestingSessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=test_engine
)


@pytest.fixture()
def client():

    Base.metadata.create_all(bind=test_engine)

    db = TestingSessionLocal()

    db.add_all([
        Category(name="Personal"),
        Category(name="Study"),
        Category(name="Coding"),
        Category(name="DSA"),
        Category(name="project")
    ])

    db.commit()
    db.close()

    def override_get_db():
        db = TestingSessionLocal()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db

    with TestClient(app) as test_client:
        yield test_client

    app.dependency_overrides.clear()
    Base.metadata.drop_all(bind=test_engine)


# ---------------------------------
# AUTHENTICATION HELPER
# ---------------------------------

def get_auth_headers(
    client,
    username="biman",
    email="biman@gmail.com"
):

    response = client.post("/auth/register", json={
        "username": username,
        "email": email,
        "password": "mypassword123"
    })

    assert response.status_code == 201

    token = response.json()["access_token"]

    return {
        "Authorization": f"Bearer {token}"
    }


# ---------------------------------
# HEALTH CHECK
# ---------------------------------

def test_health_check(client):

    response = client.get("/")

    assert response.status_code == 200
    assert response.json() == {
        "message": "Note maker is running"
    }


# ---------------------------------
# NOTE CRUD TESTS
# ---------------------------------

def test_create_note(client):

    headers = get_auth_headers(client)

    response = client.post("/notes", json={
        "title": "Python",
        "content": "Learning FastAPI",
        "is_complete": False,
        "category": "Personal"
    }, headers=headers)

    assert response.status_code == 201

    data = response.json()

    assert data["title"] == "Python"
    assert data["content"] == "Learning FastAPI"
    assert data["is_complete"] is False
    assert data["category"] == "Personal"
    assert "id" in data
    assert "created_at" in data
    assert "updated_at" in data


def test_get_note(client):

    headers = get_auth_headers(client)

    response = client.get("/notes", headers=headers)

    assert response.status_code == 200
    assert isinstance(response.json(), list)


def test_update_note(client):

    headers = get_auth_headers(client)

    create_response = client.post("/notes", json={
        "title": "Learning Backend",
        "content": "REST API Fundamentals",
        "is_complete": False,
        "category": "Personal"
    }, headers=headers)

    assert create_response.status_code == 201

    note_id = create_response.json()["id"]

    response = client.put(
        f"/notes/{note_id}",
        json={
            "title": "Learning Python",
            "content": "Advance python",
            "is_complete": True
        },
        headers=headers
    )

    assert response.status_code == 200

    data = response.json()

    assert data["id"] == note_id
    assert data["title"] == "Learning Python"
    assert data["content"] == "Advance python"
    assert data["is_complete"] is True


def test_partial_update(client):

    headers = get_auth_headers(client)

    create_response = client.post("/notes", json={
        "title": "Learning Backend",
        "content": "REST API Fundamentals",
        "is_complete": False,
        "category": "Personal"
    }, headers=headers)

    assert create_response.status_code == 201

    note_id = create_response.json()["id"]

    response = client.patch(
        f"/notes/{note_id}",
        json={
            "title": "Learning Python"
        },
        headers=headers
    )

    assert response.status_code == 200

    data = response.json()

    assert data["title"] == "Learning Python"
    assert data["content"] == "REST API Fundamentals"
    assert data["is_complete"] is False


def test_delete_note(client):

    headers = get_auth_headers(client)

    create_response = client.post("/notes", json={
        "title": "FastAPI",
        "content": "API End Points Like GET,PUT,POST,DELETE",
        "is_complete": False,
        "category": "Personal"
    }, headers=headers)

    assert create_response.status_code == 201

    note_id = create_response.json()["id"]

    response = client.delete(
        f"/notes/{note_id}",
        headers=headers
    )

    assert response.status_code == 200

    data = response.json()

    assert data["message"] == "Note deleted successfully"
    assert data["deleted_note_id"] == note_id

    get_response = client.get("/notes", headers=headers)

    note_ids = [note["id"] for note in get_response.json()]

    assert note_id not in note_ids


def test_delete_nonexist_note(client):

    headers = get_auth_headers(client)

    response = client.delete(
        "/notes/999",
        headers=headers
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Note not found"


def test_update_nonexistent_note(client):

    headers = get_auth_headers(client)

    response = client.put(
        "/notes/9999",
        json={
            "title": "Updated Python",
            "content": "Learning Advanced Python",
            "is_complete": True
        },
        headers=headers
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Note not found"


# ---------------------------------
# SEARCH TEST
# ---------------------------------

def test_search_note(client):

    headers = get_auth_headers(client)

    client.post("/notes", json={
        "title": "Python",
        "content": "Learning FastAPI",
        "is_complete": False,
        "category": "Personal"
    }, headers=headers)

    response = client.get(
        "/search/Python",
        headers=headers
    )

    assert response.status_code == 200
    assert response.json()["title"] == "Python"


# ---------------------------------
# CATEGORY TEST
# ---------------------------------

def test_category_name(client):

    response = client.post("/categories", json={
        "name": "DSA"
    })

    assert response.status_code == 200 or response.status_code == 201

    data = response.json()

    assert data["name"] == "DSA"


# ---------------------------------
# REGISTRATION TESTS
# ---------------------------------

def test_user_register(client):

    response = client.post("/auth/register", json={
        "username": "biman",
        "email": "biman@gmail.com",
        "password": "mypassword123"
    })

    assert response.status_code == 201

    data = response.json()

    assert "access_token" in data
    assert data["token_type"] == "bearer"


def test_duplicate_email(client):

    client.post("/auth/register", json={
        "username": "biman",
        "email": "biman@gmail.com",
        "password": "mypassword123"
    })

    response = client.post("/auth/register", json={
        "username": "another_user",
        "email": "biman@gmail.com",
        "password": "anotherpassword123"
    })

    assert response.status_code == 409
    assert response.json()["detail"] == "Email already registered"


def test_duplicate_username(client):

    client.post("/auth/register", json={
        "username": "biman",
        "email": "biman@gmail.com",
        "password": "mypassword123"
    })

    response = client.post("/auth/register", json={
        "username": "biman",
        "email": "another@gmail.com",
        "password": "anotherpassword123"
    })

    assert response.status_code == 409
    assert response.json()["detail"] == "Username already taken"


def test_password_is_hashed(client):

    password = "mypassword123"

    client.post("/auth/register", json={
        "username": "biman",
        "email": "biman@gmail.com",
        "password": password
    })

    db = TestingSessionLocal()

    try:
        user = db.query(User).filter(
            User.email == "biman@gmail.com"
        ).first()

        assert user is not None
        assert user.password_hash != password
        assert verify_password(password, user.password_hash)

    finally:
        db.close()


# ---------------------------------
# JWT AUTHENTICATION TESTS
# ---------------------------------

def test_notes_without_token(client):

    response = client.get("/notes")

    assert response.status_code == 401


def test_notes_with_valid_token(client):

    headers = get_auth_headers(client)

    response = client.get("/notes", headers=headers)

    assert response.status_code == 200


def test_notes_with_invalid_token(client):

    headers = {
        "Authorization": "Bearer invalid_token"
    }

    response = client.get("/notes", headers=headers)

    assert response.status_code == 401


# ---------------------------------
# USER OWNERSHIP TESTS
# ---------------------------------

def test_user_cannot_access_another_users_note(client):

    # User A registers
    headers_a = get_auth_headers(
        client,
        username="user_a",
        email="usera@gmail.com"
    )

    # User A creates a note
    create_response = client.post("/notes", json={
        "title": "Private Note",
        "content": "This belongs to User A",
        "is_complete": False,
        "category": "Personal"
    }, headers=headers_a)

    assert create_response.status_code == 201

    note_id = create_response.json()["id"]

    # User B registers
    headers_b = get_auth_headers(
        client,
        username="user_b",
        email="userb@gmail.com"
    )

    # User B tries to access User A's note
    response = client.put(
        f"/notes/{note_id}",
        json={
            "title": "Hacked Note",
            "content": "Trying to modify another user's note",
            "is_complete": True
        },
        headers=headers_b
    )

    assert response.status_code == 404


def test_user_cannot_delete_another_users_note(client):

    headers_a = get_auth_headers(
        client,
        username="user_a",
        email="usera@gmail.com"
    )

    create_response = client.post("/notes", json={
        "title": "Private Note",
        "content": "User A private content",
        "is_complete": False,
        "category": "Personal"
    }, headers=headers_a)

    assert create_response.status_code == 201

    note_id = create_response.json()["id"]

    headers_b = get_auth_headers(
        client,
        username="user_b",
        email="userb@gmail.com"
    )

    response = client.delete(
        f"/notes/{note_id}",
        headers=headers_b
    )

    assert response.status_code == 404


def test_user_cannot_search_another_users_note(client):

    headers_a = get_auth_headers(
        client,
        username="user_a",
        email="usera@gmail.com"
    )

    client.post("/notes", json={
        "title": "Secret Python",
        "content": "Private information",
        "is_complete": False,
        "category": "Personal"
    }, headers=headers_a)

    headers_b = get_auth_headers(
        client,
        username="user_b",
        email="userb@gmail.com"
    )

    response = client.get(
        "/search/Secret Python",
        headers=headers_b
    )

    assert response.status_code == 404





def test_user_login(client):
    # First, register a user
    register_response = client.post(
        "/auth/register",
        json={
            "username": "loginuser",
            "email": "login@gmail.com",
            "password": "mypassword123"
        }
    )

    assert register_response.status_code == 201

    # Now login with correct credentials
    login_response = client.post(
        "/auth/login",
        json={
            "email": "login@gmail.com",
            "password": "mypassword123"
        }
    )

    assert login_response.status_code == 200

    data = login_response.json()

    assert "access_token" in data
    assert data["token_type"] == "bearer"


def test_login_wrong_password(client):
    client.post(
        "/auth/register",
        json={
            "username": "loginuser",
            "email": "login@gmail.com",
            "password": "mypassword123"
        }
    )

    response = client.post(
        "/auth/login",
        json={
            "email": "login@gmail.com",
            "password": "wrongpassword"
        }
    )

    assert response.status_code == 401


def test_login_unregistered_email(client):
    response = client.post(
        "/auth/login",
        json={
            "email": "unknown@gmail.com",
            "password": "mypassword123"
        }
    )

    assert response.status_code == 401


def test_login_token_access_protected_route(client):
    client.post(
        "/auth/register",
        json={
            "username": "loginuser",
            "email": "login@gmail.com",
            "password": "mypassword123"
        }
    )

    login_response = client.post(
        "/auth/login",
        json={
            "email": "login@gmail.com",
            "password": "mypassword123"
        }
    )

    token = login_response.json()["access_token"]

    headers = {
        "Authorization": f"Bearer {token}"
    }

    response = client.get("/notes", headers=headers)

    assert response.status_code == 200

