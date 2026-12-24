from typing import Iterator, List

from .composite import GameObject, GameObjectGroup


class GameObjectIterator(Iterator[GameObject]):
    def __init__(self, root: GameObject):
        self._pending: List[GameObject] = [root]

    def __iter__(self) -> "GameObjectIterator":
        return self

    def __next__(self) -> GameObject:
        if not self._pending:
            raise StopIteration

        current = self._pending.pop()
        if isinstance(current, GameObjectGroup):
            self._pending.extend(reversed(current.children))
        return current
