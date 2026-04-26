from abc import ABC, abstractmethod


class BasePlugin(ABC):
    name = ""

    @abstractmethod
    async def run(self, input_data, context=None):
        raise NotImplementedError
