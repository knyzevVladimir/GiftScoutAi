"""Base repository with common CRUD operations."""

from typing import Generic, TypeVar, Type

from sqlalchemy import Select, select, update, delete
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.base import Base

ModelType = TypeVar("ModelType", bound=Base)


class BaseRepository(Generic[ModelType]):
    """Base repository with common CRUD operations."""
    
    def __init__(self, model: Type[ModelType], session: AsyncSession) -> None:
        """Initialize repository.
        
        Args:
            model: SQLAlchemy model class
            session: Async database session
        """
        self.model = model
        self.session = session
    
    async def get(self, id: int) -> ModelType | None:
        """Get entity by ID.
        
        Args:
            id: Entity ID
            
        Returns:
            Entity or None
        """
        stmt = select(self.model).where(self.model.id == id)
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()
    
    async def get_by_field(self, field_name: str, value: any) -> ModelType | None:
        """Get entity by field value.
        
        Args:
            field_name: Field name
            value: Field value
            
        Returns:
            Entity or None
        """
        stmt = select(self.model).where(getattr(self.model, field_name) == value)
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()
    
    async def get_all(
        self,
        offset: int = 0,
        limit: int = 100,
    ) -> list[ModelType]:
        """Get all entities with pagination.
        
        Args:
            offset: Offset for pagination
            limit: Limit for pagination
            
        Returns:
            List of entities
        """
        stmt = select(self.model).offset(offset).limit(limit)
        result = await self.session.execute(stmt)
        return list(result.scalars().all())
    
    async def create(self, obj: ModelType) -> ModelType:
        """Create entity.
        
        Args:
            obj: Entity to create
            
        Returns:
            Created entity
        """
        self.session.add(obj)
        await self.session.flush()
        await self.session.refresh(obj)
        return obj
    
    async def update(self, obj: ModelType) -> ModelType:
        """Update entity.
        
        Args:
            obj: Entity to update
            
        Returns:
            Updated entity
        """
        await self.session.flush()
        await self.session.refresh(obj)
        return obj
    
    async def delete(self, id: int) -> bool:
        """Delete entity by ID.
        
        Args:
            id: Entity ID
            
        Returns:
            True if deleted, False if not found
        """
        stmt = delete(self.model).where(self.model.id == id)
        result = await self.session.execute(stmt)
        return result.rowcount > 0
    
    async def count(self) -> int:
        """Count all entities.
        
        Returns:
            Count of entities
        """
        stmt = select(self.model).count()
        result = await self.session.execute(stmt)
        return result.scalar()
    
    async def exists(self, id: int) -> bool:
        """Check if entity exists by ID.
        
        Args:
            id: Entity ID
            
        Returns:
            True if exists, False otherwise
        """
        return await self.get(id) is not None
