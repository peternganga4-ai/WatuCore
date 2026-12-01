"""Performance endpoints (one blueprint, split by concern)."""

from .blueprint import (bp, _org)  # noqa: F401
from .reviews import (list_reviews, my_performance, create_review, get_review,
    submit_review)  # noqa: F401
from .insights import (analytics, by_department, trend, competencies)  # noqa: F401
from .cycles import (list_cycles, create_cycle, launch_cycle)  # noqa: F401
from .goals import (list_goals, create_goal, update_goal, delete_goal)  # noqa: F401
