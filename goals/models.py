"""Database models for the goals app.

Two models are defined:

* ``Goal``          - a learning goal that belongs to exactly one user.
* ``GoalChangeLog`` - an audit trail entry created automatically by signals
                      whenever a goal is created, updated or deleted.
"""

from django.conf import settings
from django.db import models
from django.utils import timezone

from .validators import validate_topic_name


class Goal(models.Model):
    """A single learning topic a user wants to master."""

    class Status(models.TextChoices):
        NOT_STARTED = "not_started", "Not started"
        IN_PROGRESS = "in_progress", "In progress"
        COMPLETED = "completed", "Completed"

    # Each goal belongs to one user. Deleting the user deletes their goals.
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="goals",
    )
    topic = models.CharField(
        max_length=120,
        validators=[validate_topic_name],
        help_text="What do you want to learn? (e.g. 'Django REST Framework')",
    )
    description = models.TextField(
        blank=True,
        help_text="Optional details: why, resources, plan...",
    )
    target_date = models.DateField(help_text="When do you want to finish this?")
    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.NOT_STARTED,
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]  # newest first
        # Helpful DB index for the most common query: "my goals by status".
        indexes = [models.Index(fields=["user", "status"])]

    def __str__(self) -> str:
        return self.topic

    @property
    def is_overdue(self) -> bool:
        """True when the target date has passed and the goal is not finished."""
        return (
            self.status != self.Status.COMPLETED
            and self.target_date < timezone.localdate()
        )


class GoalChangeLog(models.Model):
    """Audit record for every create / update / delete of a Goal.

    Written automatically from signal handlers (see ``signals.py``).
    ``goal`` may become NULL after a delete, so ``topic`` is stored as a
    snapshot to keep the log readable forever.
    """

    class Action(models.TextChoices):
        CREATED = "created", "Created"
        UPDATED = "updated", "Updated"
        DELETED = "deleted", "Deleted"

    goal = models.ForeignKey(
        Goal,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="change_logs",
    )
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="goal_change_logs",
    )
    topic = models.CharField(max_length=120)  # snapshot of the goal topic
    action = models.CharField(max_length=20, choices=Action.choices)
    detail = models.CharField(max_length=255, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self) -> str:
        return f"{self.get_action_display()} - {self.topic}"
