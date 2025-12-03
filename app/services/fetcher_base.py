from abc import ABC, abstractmethod

class NewsFetcher(ABC):

    @abstractmethod
    async def fetch(self):
        "Fetcha and return a list of articles"
        pass