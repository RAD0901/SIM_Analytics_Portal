import sys

sys.path.append("/app")
from app.database.connection import engine
from app.models import UserRole
from sqlalchemy import MetaData, inspect

# Check current SQLAlchemy metadata state
metadata = MetaData()
metadata.reflect(bind=engine)

print("=== ENUM INVESTIGATION ===")
print("\n1. Database enum definition:")
inspector = inspect(engine)
for enum_info in inspector.get_enums():
    if enum_info["name"] == "user_role":
        print(f"   Database user_role: {enum_info['labels']}")

print("\n2. Python enum definition:")
for role in UserRole:
    print(f'   {role.name} = "{role.value}"')

print("\n3. SQLAlchemy table definition:")
roles_table = metadata.tables.get("roles")
if roles_table is not None:
    for column in roles_table.columns:
        if column.name == "name":
            print(f"   Column type: {column.type}")
            print(f"   Column type class: {type(column.type)}")
else:
    print("   Roles table not found in metadata")

print("\n4. Engine pool info:")
print(f"   Pool size: {engine.pool.size()}")
print(f"   Pool checked out: {engine.pool.checkedout()}")

# 5. Test enum creation directly
print("\n5. Direct enum test:")
from sqlalchemy import Enum

try:
    test_enum = Enum(UserRole, name="test_user_role")
    print(f"   Enum creation successful: {test_enum}")
except Exception as e:
    print(f"   Enum creation failed: {e}")
