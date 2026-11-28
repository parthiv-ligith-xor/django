"""Caching helpers for a user's progress summary.

The summary is a small dictionary of counts (total / per status / overdue /
completion percent). It is expensive-ish to compute (several SQL aggregate
queries) but cheap to cache.

Refresh behaviour
-----------------
* On read: if the summary is not in the cache it is computed and stored for
  ``settings.PROGRESS_SUMMARY_CACHE_TIMEOUT`` seconds.
* On write: every create / update / delete of a Goal invalidates the cache for
  that goal's owner (see ``signals.py``), so the next page load recomputes it.
  This is the "appropriate refresh" behaviour: users always see fresh numbers
  after changing data, while repeated read-only page loads hit the cache.
"""

from django.conf import settings
from django.core.cache import cache
from django.db.models import Count, Q
from django.utils import timezone

from .models import Goal

_CACHE_KEY_TEMPLATE = "progress_summary:user:{user_id}"


def progress_summary_cache_key(user_id: int) -> str:
    """Return the cache key used for a given user's progress summary."""
    return _CACHE_KEY_TEMPLATE.format(user_id=user_id)


def compute_progress_summary(user) -> dict:
    """Compute the progress summary straight from the database (no cache)."""
    today = timezone.localdate()
    goals = Goal.objects.filter(user=user)

    counts = goals.aggregate(
        total=Count("id"),
        not_started=Count("id", filter=Q(status=Goal.Status.NOT_STARTED)),
        in_progress=Count("id", filter=Q(status=Goal.Status.IN_PROGRESS)),
        completed=Count("id", filter=Q(status=Goal.Status.COMPLETED)),
    )
    overdue = (
        goals.filter(target_date__lt=today)
        .exclude(status=Goal.Status.COMPLETED)
        .count()
    )

    total = counts["total"] or 0
    completed = counts["completed"] or 0
    completion_percent = round(completed / total * 100) if total else 0

    return {
        "total": total,
        "not_started": counts["not_started"],
        "in_progress": counts["in_progress"],
        "completed": completed,
        "overdue": overdue,
        "completion_percent": completion_percent,
        "generated_at": timezone.now().isoformat(),
    }


def get_progress_summary(user) -> dict:
    """Return the user's progress summary, using the cache when possible."""
    key = progress_summary_cache_key(user.id)
    summary = cache.get(key)
    if summary is None:
        summary = compute_progress_summary(user)
        cache.set(key, summary, timeout=settings.PROGRESS_SUMMARY_CACHE_TIMEOUT)
    return summary


def invalidate_progress_summary(user_id: int) -> None:
    """Delete the cached summary so it is recomputed on the next request."""
    cache.delete(progress_summary_cache_key(user_id))
