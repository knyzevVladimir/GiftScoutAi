"""Tests for gift API endpoints."""

import pytest

from app.models.gift import Gift


@pytest.mark.asyncio
async def test_list_gifts(test_client, test_session):
    """Test listing gifts."""
    # Create test data
    gift = Gift(gift_id="test1", name="Test Gift", collection="Test", rarity="Rare")
    test_session.add(gift)
    await test_session.commit()
    
    response = await test_client.get("/gifts")
    
    assert response.status_code == 200
    data = response.json()
    assert "items" in data
    assert "total" in data
    assert len(data["items"]) >= 1


@pytest.mark.asyncio
async def test_get_gift(test_client, test_session):
    """Test getting a specific gift."""
    gift = Gift(gift_id="test1", name="Test Gift", collection="Test", rarity="Rare")
    test_session.add(gift)
    await test_session.commit()
    await test_session.refresh(gift)
    
    response = await test_client.get(f"/gifts/{gift.id}")
    
    assert response.status_code == 200
    data = response.json()
    assert data["id"] == gift.id
    assert data["name"] == "Test Gift"


@pytest.mark.asyncio
async def test_get_gift_not_found(test_client):
    """Test getting non-existent gift."""
    response = await test_client.get("/gifts/99999")
    
    assert response.status_code == 404


@pytest.mark.asyncio
async def test_search_gifts(test_client, test_session):
    """Test searching gifts."""
    gift = Gift(gift_id="test1", name="Rare Gift", collection="Test", rarity="Rare")
    test_session.add(gift)
    await test_session.commit()
    
    response = await test_client.get("/gifts/search/query?query=Rare")
    
    assert response.status_code == 200
    data = response.json()
    assert "items" in data
    assert len(data["items"]) >= 1


@pytest.mark.asyncio
async def test_get_collections(test_client, test_session):
    """Test getting collections."""
    gift = Gift(gift_id="test1", name="Test Gift", collection="Test Collection", rarity="Rare")
    test_session.add(gift)
    await test_session.commit()
    
    response = await test_client.get("/gifts/metadata/collections")
    
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)
    assert "Test Collection" in data


@pytest.mark.asyncio
async def test_get_rarities(test_client, test_session):
    """Test getting rarities."""
    gift = Gift(gift_id="test1", name="Test Gift", collection="Test", rarity="Rare")
    test_session.add(gift)
    await test_session.commit()
    
    response = await test_client.get("/gifts/metadata/rarities")
    
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)
    assert "Rare" in data


@pytest.mark.asyncio
async def test_health_check(test_client):
    """Test health check endpoint."""
    response = await test_client.get("/health")
    
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"
    assert "app_name" in data
    assert "app_env" in data
