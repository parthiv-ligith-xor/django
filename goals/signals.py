"""Signal handlers.

These connect database model events to two side effects:

1. Writing an audit row into ``GoalChangeLog`` every time a Goal is saved or
   deleted (so we keep a history of changes).
2. Invalidating the owner's cached progress summary so the numbers refresh.

Signals are registered in ``apps.py`` (``GoalsConfig.ready``).
"""

from django.db.models.signals import post_delete, post_save
from django.dispatch import receiver

from .cache_utils import invalidate_progress_summary
from .models import Goal, GoalChangeLog


@receiver(post_save, sender=Goal)
def log_goal_saved(sender, instance: Goal, created: bool, **kwargs) -> None:
    """Record a 'created' or 'updated' entry and refresh the cached summary."""
    action = (
        GoalChangeLog.Action.CREATED if created else GoalChangeLog.Action.UPDATED
    )
    detail = (
        f"status={instance.get_status_display()}; "
        f"target_date={instance.target_date.isoformat()}"
    )
    GoalChangeLog.objects.create(
        goal=instance,
        user=instance.user,
        topic=instance.topic,
        action=action,
        detail=detail[:255],
    )
    invalidate_progress_summary(instance.user_id)


@receiver(post_delete, sender=Goal)
def log_goal_deleted(sender, instance: Goal, **kwargs) -> None:
    """Record a 'deleted' entry and refresh the cached summary."""
    GoalChangeLog.objects.create(
        goal=None,  # the goal no longer exists
        user=instance.user,
        topic=instance.topic,
        action=GoalChangeLog.Action.DELETED,
        detail="goal deleted",
    )
    invalidate_progress_summary(instance.user_id)
