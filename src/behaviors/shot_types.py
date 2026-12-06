from abc import ABC, abstractmethod
from typing import Any


def get_player_position():
    pass


class ShotType(ABC):
    @abstractmethod
    def __call__(self, *args: Any, **kwds: Any) -> Any:
        pass


class NoShot(ShotType):
    def __call__(self, *args: Any, **kwds: Any) -> None:
        return super().__call__(*args, **kwds)
