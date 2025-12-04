from abc import ABC, abstractmethod
from typing import List, Dict, Any

class NewsFetcher(ABC):
    """
    Base abstract class for news fetchers.
    Implementations must provide an async `fetch()` method that returns
    a list of article dicts with the common keys used by the app.
    """

    @abstractmethod
    async def fetch(self) -> List[Dict[str, Any]]:
        """Fetch and return a list of article dicts"""
        raise NotImplementedError
