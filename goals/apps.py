from django.apps import AppConfig


class GoalsConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "goals"

    def ready(self) -> None:
        # Importing the module registers the signal receivers.
        from . import signals  # noqa: F401
