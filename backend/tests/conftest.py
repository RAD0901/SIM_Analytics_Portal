"""
Test fixtures and utilities for SIM Analytics Platform
"""

import asyncio
from typing import AsyncGenerator, Generator

import pytest
from app.auth import get_password_hash
from app.core.config import get_settings
from app.database import Base, get_db
from app.main import app
from app.models import User
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.orm import sessionmaker

settings = get_settings()

# Test database URL
TEST_DATABASE_URL = "sqlite+aiosqlite:///./test.db"

# Create test engine and session
test_engine = create_async_engine(TEST_DATABASE_URL, echo=True, future=True)

TestSessionLocal = async_sessionmaker(
    test_engine, class_=AsyncSession, expire_on_commit=False
)


@pytest.fixture(scope="session")
def event_loop() -> Generator:
    """Create an instance of the default event loop for the test session."""
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()


@pytest.fixture(scope="session")
async def setup_database():
    """Set up test database"""
    async with test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield
    async with test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)


@pytest.fixture
async def db_session(setup_database) -> AsyncGenerator[AsyncSession, None]:
    """Get test database session"""
    async with TestSessionLocal() as session:
        yield session


@pytest.fixture
def override_get_db(db_session: AsyncSession):
    """Override get_db dependency"""

    async def _override_get_db():
        yield db_session

    return _override_get_db


@pytest.fixture
def client(override_get_db) -> TestClient:
    """Create test client"""
    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()


@pytest.fixture
async def admin_user(db_session: AsyncSession) -> User:
    """Create admin user for testing"""
    user = User(
        email="admin@test.com",
        full_name="Test Admin",
        hashed_password=get_password_hash("testpassword"),
        role="admin",
        is_active=True,
    )
    db_session.add(user)
    await db_session.commit()
    await db_session.refresh(user)
    return user


@pytest.fixture
async def analyst_user(db_session: AsyncSession) -> User:
    """Create analyst user for testing"""
    user = User(
        email="analyst@test.com",
        full_name="Test Analyst",
        hashed_password=get_password_hash("testpassword"),
        role="analyst",
        is_active=True,
    )
    db_session.add(user)
    await db_session.commit()
    await db_session.refresh(user)
    return user


@pytest.fixture
async def viewer_user(db_session: AsyncSession) -> User:
    """Create viewer user for testing"""
    user = User(
        email="viewer@test.com",
        full_name="Test Viewer",
        hashed_password=get_password_hash("testpassword"),
        role="viewer",
        is_active=True,
    )
    db_session.add(user)
    await db_session.commit()
    await db_session.refresh(user)
    return user


@pytest.fixture
def admin_token(client: TestClient, admin_user: User) -> str:
    """Get authentication token for admin user"""
    response = client.post(
        "/api/v1/auth/login",
        data={"username": admin_user.email, "password": "testpassword"},
    )
    assert response.status_code == 200
    return response.json()["access_token"]


@pytest.fixture
def admin_headers(admin_token: str) -> dict:
    """Get authorization headers for admin user"""
    return {"Authorization": f"Bearer {admin_token}"}


@pytest.fixture
def sample_mtn_data() -> list:
    """Sample MTN provider data for testing"""
    return [
        {
            "sim_number": "89270123456789012345",
            "customer": "Customer A",
            "date_added": "2024-01-15",
            "status": "Active",
        },
        {
            "sim_number": "89270987654321098765",
            "customer": "Customer B",
            "date_added": "2024-02-20",
            "status": "Cancelled",
            "date_removed": "2024-03-15",
        },
        {
            "sim_number": "89270555666777888999",
            "customer": "Customer C",
            "date_added": "2024-03-10",
            "status": "Active",
        },
    ]


@pytest.fixture
def sample_vodacom_data() -> list:
    """Sample Vodacom provider data for testing"""
    return [
        {
            "sim_number": "89272111222333444555",
            "customer": "Customer X",
            "date_added": "2024-01-20",
            "status": "Active",
        },
        {
            "sim_number": "89272666777888999000",
            "customer": "Customer Y",
            "date_added": "2024-02-25",
            "status": "Cancelled",
            "date_removed": "2024-03-20",
        },
    ]


@pytest.fixture
def sample_techtool_data() -> list:
    """Sample TechTool data for testing"""
    return [
        {
            "sim_number": "89270123456789012345",
            "cell_number": "27821234567000000000",
            "customer": "Customer A",
            "date_added": "2024-01-15",
            "status": "Active",
        },
        {
            "sim_number": "89272111222333444555",
            "cell_number": "27827654321000000000",
            "customer": "Customer X",
            "date_added": "2024-01-20",
            "status": "Active",
        },
        {
            "sim_number": "89270999888777666555",
            "cell_number": "27823333444000000000",
            "customer": "Customer Z",
            "date_added": "2024-03-01",
            "status": "Active",
        },
    ]


# Utility functions for tests
def create_csv_content(data: list) -> str:
    """Convert list of dicts to CSV string"""
    if not data:
        return ""

    import csv
    import io

    output = io.StringIO()
    writer = csv.DictWriter(output, fieldnames=data[0].keys())
    writer.writeheader()
    writer.writerows(data)
    return output.getvalue()


def create_test_file(data: list, filename: str = "test.csv"):
    """Create a test file from data"""
    import os
    import tempfile

    content = create_csv_content(data)
    temp_file = tempfile.NamedTemporaryFile(mode="w", suffix=".csv", delete=False)
    temp_file.write(content)
    temp_file.close()
    return temp_file.name
