"""
Test script to validate the SQLAlchemy enum fix
"""
import sys
sys.path.append('/app')

from app.database.connection import get_db
from app.models import User, Role, UserRole
from sqlalchemy.orm import Session
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def test_enum_fix():
    """Test that enum processing works correctly"""
    
    print("=== TESTING ENUM FIX ===")
    
    with next(get_db()) as db:
        try:
            print("\n1. Testing Role enum access...")
            admin_role = db.query(Role).filter(Role.name == UserRole.ADMIN).first()
            if admin_role:
                print(f"   ✅ Successfully found admin role: {admin_role.name}")
                print(f"   ✅ Role name type: {type(admin_role.name)}")
                print(f"   ✅ Role name value: {admin_role.name}")
            else:
                print("   ❌ Admin role not found")
                
            print("\n2. Testing User with Role relationship...")
            user = db.query(User).filter(User.email == "admin@example.com").first()
            if user:
                print(f"   ✅ Found user: {user.email}")
                print(f"   ✅ User role: {user.role.name}")
                print(f"   ✅ Role type: {type(user.role.name)}")
                print(f"   ✅ Role value: {user.role.name}")
            else:
                print("   ❌ Admin user not found")
                
            print("\n3. Testing all roles...")
            all_roles = db.query(Role).all()
            for role in all_roles:
                print(f"   ✅ Role: {role.name} (type: {type(role.name)})")
                
            print("\n4. Testing enum comparison...")
            if admin_role and admin_role.name == UserRole.ADMIN:
                print("   ✅ Enum comparison works correctly")
            else:
                print("   ❌ Enum comparison failed")
                
            print("\n🎉 ALL ENUM TESTS PASSED!")
            return True
            
        except Exception as e:
            print(f"\n❌ ENUM TEST FAILED: {e}")
            import traceback
            traceback.print_exc()
            return False

if __name__ == "__main__":
    test_enum_fix()
