"""Tests for gift service."""

import pytest
from decimal import Decimal

from app.models.gift import Gift
from app.models.gift_price import GiftPrice
from app.repositories.gift_repository import GiftRepository
from app.repositories.price_repository import PriceRepository
from app.schemas.gift import GiftCreate
from app.services.gift_service import GiftService


@pytest.mark.asyncio
async def test_get_gift(test_session, sample_gift_data):
    """Test getting a gift."""
    gift_repo = GiftRepository(test_session)
    price_repo = PriceRepository(test_session)
    service = GiftService(gift_repo, price_repo)
    
    gift = Gift(
        gift_id=sample_gift_data["gift_id"],
        name=sample_gift_data["name"],
        collection=sample_gift_data["collection"],
        rarity=sample_gift_data["rarity"],
    )
    
    created = await gift_repo.create(gift)
    retrieved = await service.get_gift(created.id)
    
    assert retrieved is not None
    assert retrieved.id == created.id


@pytest.mark.asyncio
async def test_get_gift_by_external_id(test_session, sample_gift_data):
    """Test getting a gift by external ID."""
    gift_repo = GiftRepository(test_session)
    price_repo = PriceRepository(test_session)
    service = GiftService(gift_repo, price_repo)
    
    gift = Gift(
        gift_id=sample_gift_data["gift_id"],
        name=sample_gift_data["name"],
        collection=sample_gift_data["collection"],
        rarity=sample_gift_data["rarity"],
    )
    
    await gift_repo.create(gift)
    retrieved = await service.get_gift_by_external_id(sample_gift_data["gift_id"])
    
    assert retrieved is not None
    assert retrieved.gift_id == sample_gift_data["gift_id"]


@pytest.mark.asyncio
async def test_create_gift(test_session, sample_gift_data):
    """Test creating a gift."""
    gift_repo = GiftRepository(test_session)
    price_repo = PriceRepository(test_session)
    service = GiftService(gift_repo, price_repo)
    
    gift_create = GiftCreate(
        gift_id=sample_gift_data["gift_id"],
        name=sample_gift_data["name"],
        collection=sample_gift_data["collection"],
        rarity=sample_gift_data["rarity"],
        background_color=sample_gift_data["background_color"],
        image_url=sample_gift_data["image_url"],
    )
    
    created = await service.create_gift(gift_create)
    
    assert created.id is not None
    assert created.gift_id == sample_gift_data["gift_id"]


@pytest.mark.asyncio
async def test_create_gift_duplicate(test_session, sample_gift_data):
    """Test creating duplicate gift returns existing."""
    gift_repo = GiftRepository(test_session)
    price_repo = PriceRepository(test_session)
    service = GiftService(gift_repo, price_repo)
    
    gift_create = GiftCreate(
        gift_id=sample_gift_data["gift_id"],
        name=sample_gift_data["name"],
        collection=sample_gift_data["collection"],
        rarity=sample_gift_data["rarity"],
    )
    
    # Create first gift
    created1 = await service.create_gift(gift_create)
    
    # Create duplicate
    created2 = await service.create_gift(gift_create)
    
    assert created1.id == created2.id


@pytest.mark.asyncio
async def test_search_gifts(test_session):
    """Test searching gifts."""
    gift_repo = GiftRepository(test_session)
    price_repo = PriceRepository(test_session)
    service = GiftService(gift_repo, price_repo)
    
    await gift_repo.create(Gift(gift_id="gift1", name="Rare Gift", collection="Collection A", rarity="Rare"))
    await gift_repo.create(Gift(gift_id="gift2", name="Common Gift", collection="Collection B", rarity="Common"))
    
    results = await service.search_gifts(query="Rare")
    assert len(results) >= 1
    
    results = await service.search_gifts(collection="Collection A")
    assert len(results) >= 1


@pytest.mark.asyncio
async def test_get_collections(test_session):
    """Test getting collections."""
    gift_repo = GiftRepository(test_session)
    price_repo = PriceRepository(test_session)
    service = GiftService(gift_repo, price_repo)
    
    await gift_repo.create(Gift(gift_id="gift1", name="Gift 1", collection="Collection A", rarity="Rare"))
    await gift_repo.create(Gift(gift_id="gift2", name="Gift 2", collection="Collection B", rarity="Common"))
    
    collections = await service.get_collections()
    
    assert len(collections) == 2
    assert "Collection A" in collections


@pytest.mark.asyncio
async def test_get_rarities(test_session):
    """Test getting rarities."""
    gift_repo = GiftRepository(test_session)
    price_repo = PriceRepository(test_session)
    service = GiftService(gift_repo, price_repo)
    
    await gift_repo.create(Gift(gift_id="gift1", name="Gift 1", collection="Collection A", rarity="Rare"))
    await gift_repo.create(Gift(gift_id="gift2", name="Gift 2", collection="Collection B", rarity="Common"))
    
    rarities = await service.get_rarities()
    
    assert len(rarities) == 2
    assert "Rare" in rarities
