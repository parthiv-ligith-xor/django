"""Django admin configuration.

``Goal`` is fully editable by staff. ``GoalChangeLog`` is read-only on purpose:
it is an audit trail written by signals, so it must not be edited by hand.
"""

from django.contrib import admin

from .models import Goal, GoalChangeLog


@admin.register(Goal)
class GoalAdmin(admin.ModelAdmin):
    list_display = ("topic", "user", "status", "target_date", "is_overdue", "created_at")
    list_filter = ("status", "target_date", "user")
    search_fields = ("topic", "description", "user__username")
    date_hierarchy = "target_date"
    ordering = ("-created_at",)
    list_select_related = ("user",)

    @admin.display(boolean=True, description="Overdue?")
    def is_overdue(self, obj: Goal) -> bool:
        return obj.is_overdue


@admin.register(GoalChangeLog)
class GoalChangeLogAdmin(admin.ModelAdmin):
    list_display = ("created_at", "action", "topic", "user", "goal")
    list_filter = ("action", "user")
    search_fields = ("topic", "user__username")
    date_hierarchy = "created_at"
    list_select_related = ("user", "goal")

    # Read-only: the log is produced by signals, not by humans.
    def has_add_permission(self, request) -> bool:
        return False

    def has_change_permission(self, request, obj=None) -> bool:
        return False
