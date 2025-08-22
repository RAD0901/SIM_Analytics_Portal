import sys

sys.path.append("/app")
from app.database.connection import engine
from sqlalchemy import text

with engine.connect() as conn:
    result = conn.execute(
        text(
            "SELECT u.id, u.email, u.name, u.is_active, r.name as role_name FROM users u JOIN roles r ON u.role_id = r.id WHERE u.email = :email"
        ),
        {"email": "admin@example.com"},
    )
    for row in result:
        print(f"User: {row[1]}, Role: {row[4]}")
