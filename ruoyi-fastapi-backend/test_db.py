import asyncio
from config.database import async_engine
from sqlalchemy import text


async def test():
    async with async_engine.connect() as conn:
        result = await conn.execute(text('SELECT 1'))
        print('MySQL OK:', result.scalar())


asyncio.run(test())
