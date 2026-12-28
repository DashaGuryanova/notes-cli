"""Конфигурация pytest: гарантирует импортируемость src/ при запуске из любой папки."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
