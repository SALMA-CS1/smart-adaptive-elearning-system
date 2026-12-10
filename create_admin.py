
from getpass import getpass
from werkzeug.security import generate_password_hash

from database import create_database, create_user, get_user_by_email


def main():
    create_database()

    print("=== Elevate | Create Admin Account ===")

    full_name = input("Admin name: ").strip()
    email = input("Admin email: ").strip().lower()
    password = getpass("Admin password: ")
    confirm_password = getpass("Confirm password: ")

    if not full_name or not email:
        print("Name and email are required.")
        return

    if len(password) < 8:
        print("Password must contain at least 8 characters.")
        return

    if password != confirm_password:
        print("Passwords do not match.")
        return

    if get_user_by_email(email):
        print("This email is already registered.")
        return

    password_hash = generate_password_hash(password)

    create_user(
        full_name=full_name,
        email=email,
        password_hash=password_hash,
        role="admin"
    )

    print("\nAdmin account created successfully!")


if __name__ == "__main__":
    main()
