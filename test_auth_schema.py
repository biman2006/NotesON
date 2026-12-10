
from backend.schemas import UserRegister, UserLogin

user = UserRegister(
    username="biman",
    email="biman@gmail.com",
    password="mypassword123"
)

print(user)

login = UserLogin(
    email="biman@gmail.com",
    password="mypassword123"
)

print(login)
