from abc import ABC, abstractmethod

# Define the interface using an Abstract Base Class (ABC)
class Repository(ABC):
    @abstractmethod
    def create(self, item: any):
        """Creates a new item"""
        pass

    @abstractmethod
    def get(self, item_id: str):
        """Gets an item by id"""
        pass

