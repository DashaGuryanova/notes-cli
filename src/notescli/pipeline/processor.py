"""Конвейер: последовательное применение преобразователей к заметкам."""
from typing import Any, Callable, Dict, Iterator, List

Note = Dict[str, Any]


class NotesPipeline:
    """Хранит шаги (фабричные функции) и применяет их по порядку."""

    def __init__(self, steps: List[Callable]) -> None:
        self._steps: List[Callable] = list(steps)

    def process(self, notes: List[Note]) -> List[Note]:
        """Применяет все шаги последовательно и возвращает результат."""
        current = list(notes)
        for step in self._steps:
            current = step(current)
        return current

    def __len__(self) -> int:
        """Количество шагов в конвейере."""
        return len(self._steps)

    def __iter__(self) -> Iterator[Callable]:
        """Итерация по шагам конвейера."""
        return iter(self._steps)
