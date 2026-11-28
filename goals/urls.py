"""URL patterns for the goals app (mounted at the site root)."""

from django.urls import path

from . import views

urlpatterns = [
    # Dashboard / list
    path("", views.goal_list, name="goal-list"),
    # Auth (sign up; login/logout live in core/urls.py)
    path("signup/", views.signup, name="signup"),
    # Goal CRUD
    path("goals/new/", views.goal_create, name="goal-create"),
    path("goals/<int:pk>/", views.goal_detail, name="goal-detail"),
    path("goals/<int:pk>/edit/", views.goal_update, name="goal-update"),
    path("goals/<int:pk>/delete/", views.goal_delete, name="goal-delete"),
    # JSON summary endpoint
    path("summary/", views.summary_json, name="goal-summary-json"),
]
