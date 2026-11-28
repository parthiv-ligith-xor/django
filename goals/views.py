"""Views for the goals app.

Kept as plain function-based views: they are short, explicit and easy to read.

Ownership rule
--------------
Every goal lookup goes through ``_get_user_goal_or_404`` which filters by
``user=request.user``. A user can therefore never read or edit someone else's
goal: an unknown / foreign id simply returns HTTP 404.
"""

from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render

from .cache_utils import get_progress_summary
from .forms import GoalForm, SignUpForm
from .models import Goal


def _get_user_goal_or_404(request, pk: int) -> Goal:
    """Fetch a goal that belongs to the logged-in user (or raise 404)."""
    return get_object_or_404(Goal, pk=pk, user=request.user)


# ---------------------------------------------------------------------------
# Authentication
# ---------------------------------------------------------------------------
def signup(request):
    """Register a new user and log them in immediately."""
    if request.method == "POST":
        form = SignUpForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, f"Welcome, {user.username}! Your account is ready.")
            return redirect("goal-list")
        messages.error(request, "Please fix the errors below and try again.")
    else:
        form = SignUpForm()
    return render(request, "registration/signup.html", {"form": form})


# ---------------------------------------------------------------------------
# CRUD
# ---------------------------------------------------------------------------
@login_required
def goal_list(request):
    """Show the logged-in user's goals plus a cached progress summary."""
    goals = Goal.objects.filter(user=request.user)
    summary = get_progress_summary(request.user)
    context = {"goals": goals, "summary": summary}
    return render(request, "goals/goal_list.html", context)


@login_required
def goal_detail(request, pk: int):
    """Show a single goal and its change history."""
    goal = _get_user_goal_or_404(request, pk)
    return render(request, "goals/goal_detail.html", {"goal": goal})


@login_required
def goal_create(request):
    """Create a goal owned by the current user."""
    if request.method == "POST":
        form = GoalForm(request.POST)
        if form.is_valid():
            goal = form.save(commit=False)
            goal.user = request.user  # never trust a user id from the form
            goal.save()
            messages.success(request, f'Goal "{goal.topic}" was created.')
            return redirect("goal-detail", pk=goal.pk)
        messages.error(request, "Could not save the goal. Please check the errors below.")
    else:
        form = GoalForm()
    return render(request, "goals/goal_form.html", {"form": form, "is_edit": False})


@login_required
def goal_update(request, pk: int):
    """Edit a goal owned by the current user."""
    goal = _get_user_goal_or_404(request, pk)
    if request.method == "POST":
        form = GoalForm(request.POST, instance=goal)
        if form.is_valid():
            goal = form.save()
            messages.success(request, f'Goal "{goal.topic}" was updated.')
            return redirect("goal-detail", pk=goal.pk)
        messages.error(request, "Could not update the goal. Please check the errors below.")
    else:
        form = GoalForm(instance=goal)
    return render(
        request,
        "goals/goal_form.html",
        {"form": form, "is_edit": True, "goal": goal},
    )


@login_required
def goal_delete(request, pk: int):
    """Delete a goal after a confirmation step (POST only)."""
    goal = _get_user_goal_or_404(request, pk)
    if request.method == "POST":
        topic = goal.topic
        goal.delete()
        messages.success(request, f'Goal "{topic}" was deleted.')
        return redirect("goal-list")
    # GET -> show the confirmation page.
    return render(request, "goals/goal_delete_confirm.html", {"goal": goal})


# ---------------------------------------------------------------------------
# JSON summary endpoint
# ---------------------------------------------------------------------------
@login_required
def summary_json(request):
    """Return the current user's progress summary as JSON.

    Example:
        GET /summary/  ->
        {
          "user": "alice",
          "total": 5,
          "not_started": 1,
          "in_progress": 2,
          "completed": 2,
          "overdue": 1,
          "completion_percent": 40,
          "generated_at": "2026-11-28T10:00:00+00:00"
        }
    """
    summary = get_progress_summary(request.user)
    return JsonResponse({"user": request.user.username, **summary})
