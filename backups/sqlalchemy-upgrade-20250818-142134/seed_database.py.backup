"""
Seed Data Script for SIM Analytics Platform
Creates initial roles, permissions, and admin user
"""

import asyncio
import os
import sys
from datetime import datetime, timezone, timedelta
from sqlalchemy.orm import Session
from passlib.context import CryptContext
import csv
import io
import random
from typing import List

# Add the backend directory to Python path
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

from app.models import (
    Base, Role, Permission, RolePermission, User,
    UserRole
)
from app.database.connection import get_db_session, engine

# Check if we're running in Docker or local environment
import socket

def is_docker_environment():
    """Check if we're running inside Docker"""
    try:
        # Try to resolve 'postgres' hostname
        socket.gethostbyname('postgres')
        return True
    except socket.gaierror:
        return False

def get_database_url():
    """Get appropriate database URL based on environment"""
    if is_docker_environment():
        return "postgresql://sim_user:sim_password@postgres:5432/sim_analytics"
    else:
        # Use localhost for local development
        return "postgresql://sim_user:sim_password@localhost:5432/sim_analytics"

# Override the engine configuration if not in Docker
if not is_docker_environment():
    from sqlalchemy import create_engine
    from app.database.connection import SessionLocal
    
    # Create a local engine for non-Docker environments
    local_engine = create_engine(get_database_url())
    
    # Update the global engine reference
    import app.database.connection
    app.database.connection.engine = local_engine
    engine = local_engine

# Password hashing
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def hash_password(password: str) -> str:
    return pwd_context.hash(password)

def create_permissions(db: Session) -> dict:
    """Create all permissions for the system"""
    permissions_data = [
        # User management
        ("users.create", "Create new users", "users", "create"),
        ("users.read", "View user information", "users", "read"),
        ("users.update", "Update user information", "users", "update"),
        ("users.delete", "Delete users", "users", "delete"),
        
        # Import management
        ("imports.create", "Upload and create import batches", "imports", "create"),
        ("imports.read", "View import batches and data", "imports", "read"),
        ("imports.update", "Update import batch settings", "imports", "update"),
        ("imports.delete", "Delete import batches", "imports", "delete"),
        ("imports.process", "Process import data", "imports", "process"),
        
        # Data analysis
        ("analysis.read", "View analysis results", "analysis", "read"),
        ("analysis.create", "Run new analysis", "analysis", "create"),
        ("analysis.export", "Export analysis data", "analysis", "export"),
        
        # Reporting
        ("reports.create", "Generate new reports", "reports", "create"),
        ("reports.read", "View and download reports", "reports", "read"),
        ("reports.delete", "Delete reports", "reports", "delete"),
        
        # Dashboard
        ("dashboard.read", "View dashboard metrics", "dashboard", "read"),
        
        # Settings
        ("settings.read", "View system settings", "settings", "read"),
        ("settings.update", "Update system settings", "settings", "update"),
        
        # Audit logs
        ("audit.read", "View audit logs", "audit", "read"),
        
        # System administration
        ("system.backup", "Create system backups", "system", "backup"),
        ("system.maintenance", "Perform system maintenance", "system", "maintenance"),
    ]
    
    permissions = {}
    for name, description, resource, action in permissions_data:
        permission = Permission(
            name=name,
            description=description,
            resource=resource,
            action=action
        )
        db.add(permission)
        permissions[name] = permission
    
    db.commit()
    return permissions

def create_roles(db: Session, permissions: dict) -> dict:
    """Create roles and assign permissions"""
    
    # Create roles
    admin_role = Role(name=UserRole.ADMIN, description="Full system administrator access")
    analyst_role = Role(name=UserRole.ANALYST, description="Data analysis and reporting access")
    viewer_role = Role(name=UserRole.VIEWER, description="Read-only access to data and reports")
    
    db.add_all([admin_role, analyst_role, viewer_role])
    db.commit()
    
    # Admin permissions (all permissions)
    admin_permissions = list(permissions.keys())
    
    # Analyst permissions (everything except user management and system admin)
    analyst_permissions = [
        "imports.create", "imports.read", "imports.update", "imports.process",
        "analysis.read", "analysis.create", "analysis.export",
        "reports.create", "reports.read", "reports.delete",
        "dashboard.read",
        "settings.read",
    ]
    
    # Viewer permissions (read-only)
    viewer_permissions = [
        "imports.read",
        "analysis.read",
        "reports.read",
        "dashboard.read",
        "settings.read",
    ]
    
    # Assign permissions to roles
    role_permission_assignments = [
        (admin_role, admin_permissions),
        (analyst_role, analyst_permissions),
        (viewer_role, viewer_permissions),
    ]
    
    for role, permission_names in role_permission_assignments:
        for permission_name in permission_names:
            if permission_name in permissions:
                role_permission = RolePermission(
                    role_id=role.id,
                    permission_id=permissions[permission_name].id
                )
                db.add(role_permission)
    
    db.commit()
    
    return {
        "admin": admin_role,
        "analyst": analyst_role,
        "viewer": viewer_role,
    }

def create_admin_user(db: Session, admin_role: Role) -> User:
    """Create default admin user"""
    admin_email = os.getenv("ADMIN_EMAIL", "admin@simanalytics.com")
    admin_password = os.getenv("ADMIN_PASSWORD", "admin123")
    admin_name = os.getenv("ADMIN_NAME", "System Administrator")
    
    admin_user = User(
        email=admin_email,
        name=admin_name,
        password_hash=hash_password(admin_password),
        is_active=True,
        role_id=admin_role.id,
        last_login=None
    )
    
    db.add(admin_user)
    db.commit()
    
    print(f"Admin user created:")
    print(f"  Email: {admin_email}")
    print(f"  Password: {admin_password}")
    print(f"  Role: Admin")
    
    return admin_user

def create_sample_users(db: Session, roles: dict) -> list:
    """Create sample users for testing"""
    sample_users = [
        {
            "email": "analyst@simanalytics.com",
            "name": "Data Analyst",
            "password": "analyst123",
            "role": roles["analyst"]
        },
        {
            "email": "viewer@simanalytics.com", 
            "name": "Report Viewer",
            "password": "viewer123",
            "role": roles["viewer"]
        }
    ]
    
    created_users = []
    for user_data in sample_users:
        user = User(
            email=user_data["email"],
            name=user_data["name"],
            password_hash=hash_password(user_data["password"]),
            is_active=True,
            role_id=user_data["role"].id,
            last_login=None
        )
        db.add(user)
        created_users.append(user)
    
    db.commit()
    
    print("\nSample users created:")
    for user_data in sample_users:
        print(f"  Email: {user_data['email']}")
        print(f"  Password: {user_data['password']}")
        print(f"  Role: {user_data['role'].name.value}")
    
    return created_users

# Sample data configurations for realistic testing
PROVIDERS = ["MTN", "Vodacom"]
CUSTOMERS = ["Customer A", "Customer B", "Customer C", "Customer D", "Customer E"]
SAMPLE_SIZE = 1000

def generate_sim_number(provider: str) -> str:
    """Generate a realistic SIM number for the provider with proper formatting"""
    if provider == "MTN":
        # MTN SIM numbers (with 8927 prefix that will be removed in processing)
        base = f"8927{random.randint(10000000000000, 19999999999999)}"
        return base.ljust(20, '0')
    else:  # Vodacom
        base = f"8927{random.randint(20000000000000, 29999999999999)}"
        return base.ljust(20, '0')

def generate_cell_number() -> str:
    """Generate a realistic South African cell number"""
    # South African cell numbers start with 27 followed by operator prefix
    prefixes = ["60", "61", "62", "63", "64", "65", "66", "67", "68", "69", 
                "70", "71", "72", "73", "74", "76", "78", "79", "81", "82", "83", "84"]
    prefix = random.choice(prefixes)
    base = f"27{prefix}{random.randint(1000000, 9999999)}"
    return base.ljust(20, '0')

def generate_provider_data(provider: str, count: int) -> List[dict]:
    """Generate sample provider data with realistic patterns"""
    data = []
    for i in range(count):
        sim_number = generate_sim_number(provider)
        # Some SIMs are cancelled (have date_removed)
        is_cancelled = random.random() < 0.25  # 25% cancellation rate
        date_added = datetime.now() - timedelta(days=random.randint(30, 730))
        
        record = {
            "sim_number": sim_number,
            "customer": random.choice(CUSTOMERS),
            "date_added": date_added.strftime("%Y-%m-%d"),
            "status": "Cancelled" if is_cancelled else random.choice(["Active", "Suspended"])
        }
        
        if is_cancelled:
            # Cancelled SIMs have removal date
            removal_date = date_added + timedelta(days=random.randint(1, 365))
            if removal_date <= datetime.now():
                record["date_removed"] = removal_date.strftime("%Y-%m-%d")
        
        data.append(record)
    return data

def generate_techtool_data(count: int) -> List[dict]:
    """Generate sample TechTool data with SIM and Cell pairs"""
    data = []
    for i in range(count):
        data.append({
            "sim_number": generate_sim_number(random.choice(PROVIDERS)),
            "cell_number": generate_cell_number(),
            "customer": random.choice(CUSTOMERS),
            "date_added": (datetime.now() - timedelta(days=random.randint(1, 365))).strftime("%Y-%m-%d"),
            "status": "Active"
        })
    return data

def create_csv_content(data: List[dict]) -> str:
    """Convert data to CSV format"""
    if not data:
        return ""
    
    # Get all possible field names from all records
    all_fields = set()
    for record in data:
        all_fields.update(record.keys())
    
    # Sort fields for consistent output
    fieldnames = sorted(list(all_fields))
    
    output = io.StringIO()
    writer = csv.DictWriter(output, fieldnames=fieldnames, extrasaction='ignore')
    writer.writeheader()
    
    # Fill missing fields with empty strings
    for record in data:
        filled_record = {field: record.get(field, "") for field in fieldnames}
        writer.writerow(filled_record)
    
    return output.getvalue()

async def create_sample_files():
    """Create sample CSV files for testing uploads"""
    import os
    
    # Create uploads directory
    uploads_dir = "uploads/samples"
    os.makedirs(uploads_dir, exist_ok=True)
    
    # Create MTN sample file (provider data)
    mtn_data = generate_provider_data("MTN", 200)
    with open(f"{uploads_dir}/mtn_sample_provider.csv", "w", newline="", encoding="utf-8") as f:
        f.write(create_csv_content(mtn_data))
    
    # Create Vodacom sample file (provider data)
    vodacom_data = generate_provider_data("Vodacom", 200)
    with open(f"{uploads_dir}/vodacom_sample_provider.csv", "w", newline="", encoding="utf-8") as f:
        f.write(create_csv_content(vodacom_data))
    
    # Create TechTool sample file (combined data)
    techtool_data = generate_techtool_data(300)
    with open(f"{uploads_dir}/techtool_sample_data.csv", "w", newline="", encoding="utf-8") as f:
        f.write(create_csv_content(techtool_data))
    
    # Create mixed data file for testing merge scenarios
    mixed_data = generate_provider_data("MTN", 50) + generate_provider_data("Vodacom", 50)
    with open(f"{uploads_dir}/mixed_provider_data.csv", "w", newline="", encoding="utf-8") as f:
        f.write(create_csv_content(mixed_data))
    
    print("✅ Sample CSV files created in uploads/samples/:")
    print("   - mtn_sample_provider.csv (200 MTN records)")
    print("   - vodacom_sample_provider.csv (200 Vodacom records)")
    print("   - techtool_sample_data.csv (300 combined records)")
    print("   - mixed_provider_data.csv (100 mixed records)")

def create_test_data_readme():
    """Create README for test data usage"""
    readme_content = """# Sample Test Data for SIM Analytics Platform

## Overview
This directory contains sample CSV files for testing the SIM Analytics Platform.

## Files Description

### Provider Data Files
- `mtn_sample_provider.csv` - Sample MTN provider data with SIM numbers, customers, and dates
- `vodacom_sample_provider.csv` - Sample Vodacom provider data
- `mixed_provider_data.csv` - Mixed provider data for testing multi-provider scenarios

### TechTool Data Files
- `techtool_sample_data.csv` - Sample TechTool data with SIM and Cell number pairs

## File Formats

### Provider Data Format
```csv
sim_number,customer,date_added,status,date_removed
89270123456789012345,Customer A,2024-01-15,Active,
89270987654321098765,Customer B,2024-02-20,Cancelled,2024-03-15
```

### TechTool Data Format  
```csv
sim_number,cell_number,customer,date_added,status
89270123456789012345,27821234567000000000,Customer A,2024-01-15,Active
```

## Business Logic Testing

### MTN Data Processing
- MTN SIM numbers contain the `8927` prefix which is removed during processing
- SIM numbers are padded to 20 digits
- Cancelled SIMs have `date_removed` populated

### Vodacom Data Processing
- Similar to MTN but with different number ranges
- Same padding and processing rules apply

### Merge Scenarios
1. **SIM-only merge**: Matches only on SIM numbers
2. **SIM+Cell merge**: Matches on both SIM and Cell numbers

### Analysis Types
The platform will generate these analysis types from the test data:
- **cancelled-sims**: SIMs with `date_removed` populated
- **active-not-linked**: Active SIMs not found in TechTool data
- **provider-only**: SIMs only in provider data
- **techtool-only**: SIMs only in TechTool data

## Usage Instructions

1. Start the application
2. Login with admin credentials
3. Navigate to Import section
4. Upload provider files first, then TechTool files
5. Configure column mapping as needed
6. Run analysis to see results
7. Generate reports for different scenarios

## Cost Calculations
- Monthly SIM cost: $50 (configurable)
- Monthly Cell cost: $75 (configurable)
- Potential savings calculated for cancelled SIMs

## Testing Scenarios

### Scenario 1: Basic Provider Upload
1. Upload `mtn_sample_provider.csv`
2. Verify SIM number processing (8927 prefix removal)
3. Check cancellation detection

### Scenario 2: TechTool Integration
1. Upload `techtool_sample_data.csv`
2. Test SIM+Cell number matching
3. Verify merge options

### Scenario 3: Cross-Provider Analysis
1. Upload both MTN and Vodacom files
2. Run comprehensive analysis
3. Generate comparative reports

### Scenario 4: Cost Analysis
1. Upload files with cancelled SIMs
2. Run cancellation analysis
3. Verify cost savings calculations
"""
    
    with open("uploads/samples/README.md", "w", encoding="utf-8") as f:
        f.write(readme_content)
    
    print("✅ Test data README created")

def seed_database():
    """Main function to seed the database"""
    print("Starting database seeding...")
    
    # Create tables if they don't exist
    Base.metadata.create_all(bind=engine)
    
    with get_db_session() as db:
        # Check if data already exists
        existing_roles = db.query(Role).count()
        if existing_roles > 0:
            print("Database already contains seed data. Skipping...")
            return
        
        try:
            # Create permissions
            print("Creating permissions...")
            permissions = create_permissions(db)
            print(f"Created {len(permissions)} permissions")
            
            # Create roles
            print("Creating roles...")
            roles = create_roles(db, permissions)
            print(f"Created {len(roles)} roles")
            
            # Create admin user
            print("Creating admin user...")
            admin_user = create_admin_user(db, roles["admin"])
            
            # Create sample users
            print("Creating sample users...")
            sample_users = create_sample_users(db, roles)
            
            # Create sample CSV files for testing uploads
            print("Creating sample CSV files for testing uploads...")
            asyncio.run(create_sample_files())
            
            # Create README for test data usage
            print("Creating README for test data usage...")
            create_test_data_readme()
            
            print(f"\nDatabase seeding completed successfully!")
            print(f"Total users created: {1 + len(sample_users)}")
            
        except Exception as e:
            print(f"Error during database seeding: {e}")
            db.rollback()
            raise

if __name__ == "__main__":
    seed_database()
