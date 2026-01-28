"""Database initialization script to create all tables."""
import asyncio

from app.db import engine
from app.models import Base


async def init_db():
    """Create all database tables defined in models."""
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    print("✅ Database tables created successfully!")


if __name__ == "__main__":
    asyncio.run(init_db())

