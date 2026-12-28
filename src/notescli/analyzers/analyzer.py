"""Класс NoteBook: хранилище заметок с магическими методами и classmethod-конструкторами."""
import json
from pathlib import Path
from typing import Any, Callable, Dict, Iterator, List, Optional

from ..decorators import count_calls, measure_time

Note = Dict[str, Any]


class NoteBook:
    """Хранит заметки, применяет преобразователи и строит статистику."""

    def __init__(self, notes: Optional[List[Note]] = None) -> None:
        self._notes: List[Note] = list(notes) if notes else []
        self._history: List[str] = []

    # --- альтернативные конструкторы (ЛР 9) ---
    @classmethod
    def from_json(cls, path: str | Path) -> "NoteBook":
        """Создаёт NoteBook, загрузив заметки из JSON-файла."""
        with open(path, encoding="utf-8") as f:
            data = json.load(f)
        if not isinstance(data, list):
            raise ValueError(f"В файле {path} должен быть JSON-массив")
        if not all(isinstance(item, dict) for item in data):
            raise ValueError(
                f"Все элементы массива в {path} должны быть объектами (словарями)"
            )
        return cls(data)

    @classmethod
    def from_notes_list(cls, notes: List[Note]) -> "NoteBook":
        """Создаёт NoteBook из готового списка словарей."""
        return cls(notes)

    # --- магические методы (ЛР 7) ---
    def __len__(self) -> int:
        """Количество заметок."""
        return len(self._notes)

    def __iter__(self) -> Iterator[Note]:
        """Позволяет итерироваться по заметкам."""
        return iter(self._notes)

    def __call__(self, transform: Callable) -> None:
        """Применяет преобразователь и запоминает его в истории."""
        self._notes = transform(self._notes)
        self._history.append(getattr(transform, "__name__", str(transform)))

    def __str__(self) -> str:
        """Красивое текстовое представление (без адреса в памяти)."""
        preview = self._notes[:3]
        lines = [
            f"  - {n.get('title', '?')} ({n.get('created_at', '?')})"
            f" [{', '.join(n.get('tags', [])) or '—'}]"
            for n in preview
        ]
        result = f"Заметки ({len(self._notes)}):\n" + "\n".join(lines)
        if len(self._notes) > 3:
            result += f"\n  ... и ещё {len(self._notes) - 3}"
        return result

    # --- функции предметной области ---
    @property
    def notes(self) -> List[Note]:
        """Копия списка заметок (инкапсуляция)."""
        return list(self._notes)

    def history(self) -> List[str]:
        """Имена применённых преобразователей."""
        return list(self._history)

    def find_duplicates(self) -> List[str]:
        """Поиск дубликатов по названию (без регистра)."""
        seen: set = set()
        duplicates: List[str] = []
        for n in self._notes:
            title = n.get("title", "").lower().strip()
            if title in seen and title not in duplicates:
                duplicates.append(title)
            seen.add(title)
        return duplicates

    @count_calls
    def group_by_tags(self) -> Dict[str, int]:
        """Группировка по тегам: тег -> количество заметок (по убыванию).

        Декоратор @count_calls: счётчик доступен как NoteBook.group_by_tags.calls.
        """
        counts: Dict[str, int] = {}
        for n in self._notes:
            for t in n.get("tags", []):
                counts[t] = counts.get(t, 0) + 1
        return dict(sorted(counts.items(), key=lambda kv: -kv[1]))

    @measure_time
    def stats_by_dates(self) -> Dict[str, Any]:
        """Статистика по датам: всего, ранняя/поздняя дата, счётчик по месяцам.

        Декоратор @measure_time пишет в лог время выполнения на уровне INFO.
        """
        dates = sorted(n.get("created_at", "") for n in self._notes if n.get("created_at"))
        by_month: Dict[str, int] = {}
        for d in dates:
            month = d[:7]
            by_month[month] = by_month.get(month, 0) + 1
        return {
            "total": len(self._notes),
            "earliest": dates[0] if dates else None,
            "latest": dates[-1] if dates else None,
            "by_month": by_month,
        }
