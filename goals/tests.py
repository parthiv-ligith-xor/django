"""Tests covering the main behaviours of the goals app.

Run with:  python manage.py test
"""

from datetime import timedelta

from django.contrib.auth.models import User
from django.core.cache import cache
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from .cache_utils import get_progress_summary
from .forms import GoalForm
from .models import Goal, GoalChangeLog


class GoalModelTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user("alice", password="pass12345")

    def test_is_overdue_true_for_past_unfinished_goal(self):
        goal = Goal.objects.create(
            user=self.user,
            topic="Django",
            target_date=timezone.localdate() - timedelta(days=1),
            status=Goal.Status.IN_PROGRESS,
        )
        self.assertTrue(goal.is_overdue)

    def test_is_overdue_false_when_completed(self):
        goal = Goal.objects.create(
            user=self.user,
            topic="Django",
            target_date=timezone.localdate() - timedelta(days=1),
            status=Goal.Status.COMPLETED,
        )
        self.assertFalse(goal.is_overdue)


class TopicValidationTests(TestCase):
    def test_valid_topic(self):
        form = GoalForm(
            data={
                "topic": "Django REST Framework",
                "target_date": timezone.localdate(),
                "status": Goal.Status.NOT_STARTED,
            }
        )
        self.assertTrue(form.is_valid(), form.errors)

    def test_too_short_topic_rejected(self):
        form = GoalForm(
            data={"topic": "Py", "target_date": timezone.localdate(), "status": "not_started"}
        )
        self.assertFalse(form.is_valid())
        self.assertIn("topic", form.errors)

    def test_symbol_only_topic_rejected(self):
        form = GoalForm(
            data={"topic": "!!!", "target_date": timezone.localdate(), "status": "not_started"}
        )
        self.assertFalse(form.is_valid())
        self.assertIn("topic", form.errors)


class AuthFlowTests(TestCase):
    def test_signup_creates_user_and_logs_in(self):
        response = self.client.post(
            reverse("signup"),
            {
                "username": "bob",
                "email": "bob@example.com",
                "password1": "SuperSecret123",
                "password2": "SuperSecret123",
            },
        )
        self.assertRedirects(response, reverse("goal-list"))
        self.assertTrue(User.objects.filter(username="bob").exists())

    def test_goal_list_requires_login(self):
        response = self.client.get(reverse("goal-list"))
        self.assertEqual(response.status_code, 302)  # redirected to login


class OwnershipTests(TestCase):
    def setUp(self):
        self.alice = User.objects.create_user("alice", password="pass12345")
        self.bob = User.objects.create_user("bob", password="pass12345")
        self.bob_goal = Goal.objects.create(
            user=self.bob, topic="Bob only", target_date=timezone.localdate()
        )

    def test_user_cannot_see_others_goal(self):
        self.client.login(username="alice", password="pass12345")
        response = self.client.get(reverse("goal-detail", args=[self.bob_goal.pk]))
        self.assertEqual(response.status_code, 404)

    def test_user_cannot_delete_others_goal(self):
        self.client.login(username="alice", password="pass12345")
        response = self.client.post(reverse("goal-delete", args=[self.bob_goal.pk]))
        self.assertEqual(response.status_code, 404)
        self.assertTrue(Goal.objects.filter(pk=self.bob_goal.pk).exists())


class SignalAndCacheTests(TestCase):
    def setUp(self):
        cache.clear()
        self.user = User.objects.create_user("alice", password="pass12345")
        self.client.login(username="alice", password="pass12345")

    def test_creating_a_goal_writes_a_change_log(self):
        self.client.post(
            reverse("goal-create"),
            {
                "topic": "Docker",
                "description": "",
                "target_date": timezone.localdate(),
                "status": Goal.Status.IN_PROGRESS,
            },
        )
        log = GoalChangeLog.objects.filter(action=GoalChangeLog.Action.CREATED).first()
        self.assertIsNotNone(log)
        self.assertEqual(log.topic, "Docker")

    def test_cache_invalidated_after_goal_creation(self):
        # Warm the cache with an empty summary.
        self.assertEqual(get_progress_summary(self.user)["total"], 0)
        # Create a goal -> signal invalidates the cache.
        Goal.objects.create(user=self.user, topic="Python", target_date=timezone.localdate())
        # Next read reflects the new total.
        self.assertEqual(get_progress_summary(self.user)["total"], 1)

    def test_summary_json_endpoint(self):
        Goal.objects.create(user=self.user, topic="Python", target_date=timezone.localdate())
        response = self.client.get(reverse("goal-summary-json"))
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(data["user"], "alice")
        self.assertEqual(data["total"], 1)
        self.assertIn("completion_percent", data)
