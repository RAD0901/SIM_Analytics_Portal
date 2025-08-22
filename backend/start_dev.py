#!/usr/bin/env python3
"""
Development startup script for SIM Analytics Platform backend
"""

import os
import subprocess
import sys
from pathlib import Path


def check_requirements():
    """Check if requirements are installed"""
    try:
        import alembic
        import fastapi
        import pandas
        import sqlalchemy

        print("✓ All required packages are installed")
        return True
    except ImportError as e:
        print(f"✗ Missing required package: {e}")
        print("Please run: pip install -r requirements.txt")
        return False


def check_database():
    """Check if database is accessible"""
    try:
        from app.database.connection import test_connection

        if test_connection():
            print("✓ Database connection successful")
            return True
        else:
            print("✗ Database connection failed")
            print("Please check your DATABASE_URL in .env file")
            return False
    except Exception as e:
        print(f"✗ Database check failed: {e}")
        return False


def check_env_file():
    """Check if .env file exists"""
    env_file = Path(".env")
    if env_file.exists():
        print("✓ .env file found")
        return True
    else:
        print("✗ .env file not found")
        print("Please copy .env.example to .env and configure it")
        return False


def run_migrations():
    """Run database migrations"""
    try:
        print("Running database migrations...")
        result = subprocess.run(
            ["alembic", "upgrade", "head"], capture_output=True, text=True
        )
        if result.returncode == 0:
            print("✓ Migrations completed successfully")
            return True
        else:
            print(f"✗ Migration failed: {result.stderr}")
            return False
    except Exception as e:
        print(f"✗ Migration error: {e}")
        return False


def create_directories():
    """Create necessary directories"""
    directories = ["uploads", "uploads/reports", "logs"]

    for directory in directories:
        Path(directory).mkdir(parents=True, exist_ok=True)

    print("✓ Created necessary directories")


def start_server(dev_mode=True):
    """Start the FastAPI server"""
    print("\nStarting SIM Analytics Platform API...")
    print("=" * 50)

    if dev_mode:
        print("Mode: Development (with auto-reload)")
        cmd = [
            "uvicorn",
            "app.main:app",
            "--reload",
            "--host",
            "0.0.0.0",
            "--port",
            "8000",
        ]
    else:
        print("Mode: Production")
        cmd = [
            "uvicorn",
            "app.main:app",
            "--host",
            "0.0.0.0",
            "--port",
            "8000",
            "--workers",
            "4",
        ]

    print("Server will be available at: http://localhost:8000")
    print("API Documentation: http://localhost:8000/docs")
    print("=" * 50)

    try:
        subprocess.run(cmd)
    except KeyboardInterrupt:
        print("\n\nServer stopped by user")
    except Exception as e:
        print(f"\n\nServer error: {e}")


def main():
    """Main startup function"""
    print("SIM Analytics Platform - Backend Startup")
    print("=" * 40)

    # Change to backend directory if not already there
    if not Path("app").exists():
        backend_dir = Path(__file__).parent
        os.chdir(backend_dir)
        print(f"Changed directory to: {backend_dir}")

    # Check if we're in development mode
    dev_mode = "--prod" not in sys.argv

    # Pre-flight checks
    print("\nPerforming pre-flight checks...")

    checks = [
        ("Environment file", check_env_file),
        ("Python packages", check_requirements),
        ("Database connection", check_database),
    ]

    all_checks_passed = True
    for check_name, check_func in checks:
        print(f"\nChecking {check_name}...")
        if not check_func():
            all_checks_passed = False

    if not all_checks_passed:
        print("\n✗ Some checks failed. Please fix the issues above.")
        sys.exit(1)

    # Create directories
    print("\nCreating directories...")
    create_directories()

    # Run migrations
    print("\nRunning database migrations...")
    if not run_migrations():
        print("Migration failed, but continuing...")

    # Start server
    start_server(dev_mode)


if __name__ == "__main__":
    main()
