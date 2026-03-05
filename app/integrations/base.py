from abc import ABC, abstractmethod


class BaseMCPServer(ABC):
    """Abstract base class for integration MCP servers."""

    @abstractmethod
    async def fetch_recent(self, channel_id: str, limit: int = 100) -> list[dict]:
        """Fetch recent messages/items from a channel/entity."""
        ...

    @abstractmethod
    async def search(self, query: str, **kwargs) -> list[dict]:
        """Search for messages/items matching query."""
        ...

    @abstractmethod
    async def list_entities(self) -> list[dict]:
        """List available channels/entities."""
        ...
