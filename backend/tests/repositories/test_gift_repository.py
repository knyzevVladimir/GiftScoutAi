"""Tests for gift repository."""

import pytest
from decimal import Decimal

from app.models.gift import Gift
from app.repositories.gift_repository import GiftRepository


@pytest.mark.asyncio
async def test_create_gift(test_session, sample_gift_data):
    """Test creating a gift."""
    repo = GiftRepository(test_session)
    
    gift = Gift(
        gift_id=sample_gift_data["gift_id"],
        name=sample_gift_data["name"],
        collection=sample_gift_data["collection"],
        rarity=sample_gift_data["rarity"],
        background_color=sample_gift_data["background_color"],
        image_url=sample_gift_data["image_url"],
    )
    
    created = await repo.create(gift)
    
    assert created.id is not None
    assert created.gift_id == sample_gift_data["gift_id"]
    assert created.name == sample_gift_data["name"]


@pytest.mark.asyncio
async def test_get_gift(test_session, sample_gift_data):
    """Test getting a gift by ID."""
    repo = GiftRepository(test_session)
    
    gift = Gift(
        gift_id=sample_gift_data["gift_id"],
        name=sample_gift_data["name"],
        collection=sample_gift_data["collection"],
        rarity=sample_gift_data["rarity"],
    )
    
    created = await repo.create(gift)
    retrieved = await repo.get(created.id)
    
    assert retrieved is not None
    assert retrieved.id == created.id
    assert retrieved.name == created.name


@pytest.mark.asyncio
async def test_get_by_gift_id(test_session, sample_gift_data):
    """Test getting a gift by external gift_id."""
    repo = GiftRepository(test_session)
    
    gift = Gift(
        gift_id=sample_gift_data["gift_id"],
        name=sample_gift_data["name"],
        collection=sample_gift_data["collection"],
        rarity=sample_gift_data["rarity"],
    )
    
    await repo.create(gift)
    retrieved = await repo.get_by_gift_id(sample_gift_data["gift_id"])
    
    assert retrieved is not None
    assert retrieved.gift_id == sample_gift_data["gift_id"]


@pytest.mark.asyncio
async def test_search_gifts(test_session, sample_gift_data):
    """Test searching gifts."""
    repo = GiftRepository(test_session)
    
    # Create multiple gifts
    await repo.create(Gift(gift_id="gift1", name="Rare Gift", collection="Collection A", rarity="Rare"))
    await repo.create(Gift(gift_id="gift2", name="Common Gift", collection="Collection B", rarity="Common"))
    await repo.create(Gift(gift_id="gift3", name="Legendary Gift", collection="Collection A", rarity="Legendary"))
    
    # Search by name
    results = await repo.search(query="Rare")
    assert len(results) >= 1
    
    # Search by collection
    results = await repo.search(collection="Collection A")
    assert len(results) >= 2
    
    # Search by rarity
    results = await repo.search(rarity="Rare")
    assert len(results) >= 1


@pytest.mark.asyncio
async def test_get_collections(test_session):
    """Test getting unique collections."""
    repo = GiftRepository(test_session)
    
    await repo.create(Gift(gift_id="gift1", name="Gift 1", collection="Collection A", rarity="Rare"))
    await repo.create(Gift(gift_id="gift2", name="Gift 2", collection="Collection B", rarity="Common"))
    await repo.create(Gift(gift_id="gift3", name="Gift 3", collection="Collection A", rarity="Legendary"))
    
    collections = await repo.get_collections()
    
    assert len(collections) == 2
    assert "Collection A" in collections
    assert "Collection B" in collections


@pytest.mark.asyncio
async def test_get_rarities(test_session):
    """Test getting unique rarities."""
    repo = GiftRepository(test_session)
    
    await repo.create(Gift(gift_id="gift1", name="Gift 1", collection="Collection A", rarity="Rare"))
    await repo.create(Gift(gift_id="gift2", name="Gift 2", collection="Collection B", rarity="Common"))
    await repo.create(Gift(gift_id="gift3", name="Gift 3", collection="Collection A", rarity="Rare"))
    
    rarities = await repo.get_rarities()
    
    assert len(rarities) == 2
    assert "Rare" in rarities
    assert "Common" in rarities


@pytest.mark.asyncio
async def test_update_gift(test_session, sample_gift_data):
    """Test updating a gift."""
    repo = GiftRepository(test_session)
    
    gift = Gift(
        gift_id=sample_gift_data["gift_id"],
        name=sample_gift_data["name"],
        collection=sample_gift_data["collection"],
        rarity=sample_gift_data["rarity"],
    )
    
    created = await repo.create(gift)
    created.name = "Updated Name"
    created.rarity = "Legendary"
    
    updated = await repo.update(created)
    
    assert updated.name == "Updated Name"
    assert updated.rarity == "Legendary"


@pytest.mark.asyncio
async def test_delete_gift(test_session, sample_gift_data):
    """Test deleting a gift."""
    repo = GiftRepository(test_session)
    
    gift = Gift(
        gift_id=sample_gift_data["gift_id"],
        name=sample_gift_data["name"],
        collection=sample_gift_data["collection"],
        rarity=sample_gift_data["rarity"],
    )
    
    created = await repo.create(gift)
    deleted = await repo.delete(created.id)
    
    assert deleted is True
    
    retrieved = await repo.get(created.id)
    assert retrieved is None
