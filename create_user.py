from getpass import getpass

from app import create_app, db
from app.models import User

app = create_app()

with app.app_context():
    username = input("Username: ").strip()
    email = input("Email: ").strip()
    password = getpass("Password: ")
    if not username or not email or not password:
        print("Error: all fields are required.")
        exit()

    existing_user = User.query.filter(
        (User.username == username) | (User.email == email)
    ).first()

    if existing_user:
        print("Error: username or email already exists.")
        exit()

    user = User(
        username=username,
        email=email,
        role="user"
    )  

    user.set_password(password)

    db.session.add(user)
    db.session.commit()

print()
print("User created successfully!")

