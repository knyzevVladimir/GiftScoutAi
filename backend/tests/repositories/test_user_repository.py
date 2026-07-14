"""Tests for user repository."""

import pytest
from decimal import Decimal

from app.models.user import User
from app.repositories.user_repository import UserRepository


@pytest.mark.asyncio
async def test_create_user(test_session, sample_user_data):
    """Test creating a user."""
    repo = UserRepository(test_session)
    
    user = User(
        telegram_id=sample_user_data["telegram_id"],
        username=sample_user_data["username"],
        notification_threshold=Decimal(str(sample_user_data["notification_threshold"])),
        watchlist=[],
    )
    
    created = await repo.create(user)
    
    assert created.id is not None
    assert created.telegram_id == sample_user_data["telegram_id"]
    assert created.username == sample_user_data["username"]


@pytest.mark.asyncio
async def test_get_user_by_telegram_id(test_session, sample_user_data):
    """Test getting a user by Telegram ID."""
    repo = UserRepository(test_session)
    
    user = User(
        telegram_id=sample_user_data["telegram_id"],
        username=sample_user_data["username"],
        notification_threshold=Decimal(str(sample_user_data["notification_threshold"])),
        watchlist=[],
    )
    
    await repo.create(user)
    retrieved = await repo.get_by_telegram_id(sample_user_data["telegram_id"])
    
    assert retrieved is not None
    assert retrieved.telegram_id == sample_user_data["telegram_id"]


@pytest.mark.asyncio
async def test_get_or_create_user(test_session, sample_user_data):
    """Test getting or creating a user."""
    repo = UserRepository(test_session)
    
    # Create user
    user = await repo.get_or_create_by_telegram_id(
        telegram_id=sample_user_data["telegram_id"],
        username=sample_user_data["username"],
    )
    
    assert user.id is not None
    assert user.telegram_id == sample_user_data["telegram_id"]
    
    # Get existing user
    user2 = await repo.get_or_create_by_telegram_id(
        telegram_id=sample_user_data["telegram_id"],
        username=sample_user_data["username"],
    )
    
    assert user2.id == user.id


@pytest.mark.asyncio
async def test_add_to_watchlist(test_session, sample_user_data):
    """Test adding gift to watchlist."""
    repo = UserRepository(test_session)
    
    user = User(
        telegram_id=sample_user_data["telegram_id"],
        username=sample_user_data["username"],
        notification_threshold=Decimal(str(sample_user_data["notification_threshold"])),
        watchlist=[],
    )
    
    created = await repo.create(user)
    updated = await repo.add_to_watchlist(created.id, 1)
    
    assert 1 in updated.watchlist
    assert len(updated.watchlist) == 1


@pytest.mark.asyncio
async def test_remove_from_watchlist(test_session, sample_user_data):
    """Test removing gift from watchlist."""
    repo = UserRepository(test_session)
    
    user = User(
        telegram_id=sample_user_data["telegram_id"],
        username=sample_user_data["username"],
        notification_threshold=Decimal(str(sample_user_data["notification_threshold"])),
        watchlist=[1, 2, 3],
    )
    
    created = await repo.create(user)
    updated = await repo.remove_from_watchlist(created.id, 2)
    
    assert 1 in updated.watchlist
    assert 2 not in updated.watchlist
    assert 3 in updated.watchlist


@pytest.mark.asyncio
async def test_update_notification_threshold(test_session, sample_user_data):
    """Test updating notification threshold."""
    repo = UserRepository(test_session)
    
    user = User(
        telegram_id=sample_user_data["telegram_id"],
        username=sample_user_data["username"],
        notification_threshold=Decimal(str(sample_user_data["notification_threshold"])),
        watchlist=[],
    )
    
    created = await repo.create(user)
    updated = await repo.update_notification_threshold(created.id, 20.0)
    
    assert updated.notification_threshold == Decimal("20.0")


@pytest.mark.asyncio
async def test_update_username(test_session, sample_user_data):
    """Test updating username."""
    repo = UserRepository(test_session)
    
    user = User(
        telegram_id=sample_user_data["telegram_id"],
        username=sample_user_data["username"],
        notification_threshold=Decimal(str(sample_user_data["notification_threshold"])),
        watchlist=[],
    )
    
    created = await repo.create(user)
    updated = await repo.update_username(created.id, "newusername")
    
    assert updated.username == "newusername"
