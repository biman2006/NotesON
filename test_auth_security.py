from backend.core.security import hashed_password, verify_password

password = "mypassword123"

hashed = hashed_password(password)

print("Hashed password:", hashed)
print("Correct password:", verify_password(password, hashed))
print("Wrong password:", verify_password("wrong123", hashed))