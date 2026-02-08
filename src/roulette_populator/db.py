"""Database access layer for MongoDB."""

from __future__ import annotations

from motor.motor_asyncio import AsyncIOMotorClient

from roulette_populator.models import Topic


class DatabaseClient:
    """Async MongoDB client wrapper."""

    def __init__(self, mongodb_uri: str) -> None:
        """Initialize the database client.

        Args:
            mongodb_uri: MongoDB connection string.
        """

        self._client = AsyncIOMotorClient(mongodb_uri)

    async def insert_topics(self, topics: list[Topic]) -> int:
        """Insert topics into the roulette_db.topics collection.

        Args:
            topics: Topics to insert.

        Returns:
            Number of inserted documents.
        """

        if not topics:
            return 0

        collection = self._client.roulette_db.topics
        payload = [topic.model_dump(mode="json") for topic in topics]
        result = await collection.insert_many(payload)
        return len(result.inserted_ids)

    async def close(self) -> None:
        """Close the database client."""

        self._client.close()
