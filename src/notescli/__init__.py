"""notescli — консольная система управления заметками."""
from .analyzers.analyzer import NoteBook
from .decorators.tools import (
    cache_result, count_calls, log_calls, measure_time, retry,
)
from .factories.transformers import (
    create_date_filter, create_keyword_search, create_pipeline,
    create_sorter, create_tag_filter,
)
from .logger import setup_logging
from .pipeline.processor import NotesPipeline

__version__ = "1.0.0"
__all__ = [
    "NoteBook", "NotesPipeline", "setup_logging",
    "create_tag_filter", "create_date_filter", "create_keyword_search",
    "create_sorter", "create_pipeline",
    "log_calls", "count_calls", "retry", "measure_time", "cache_result",
]
