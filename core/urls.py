"""Root URL configuration.

Routes the admin site, the built-in authentication views (login / logout) and
the "goals" app. Keeping auth URLs here makes the login/logout flow easy to see.
"""

from django.contrib import admin
from django.contrib.auth import views as auth_views
from django.urls import include, path

urlpatterns = [
    path("admin/", admin.site.urls),
    # Authentication: Django ships ready-made login/logout views.
    path(
        "login/",
        auth_views.LoginView.as_view(template_name="registration/login.html"),
        name="login",
    ),
    path("logout/", auth_views.LogoutView.as_view(), name="logout"),
    # All goal related pages (list, create, edit, delete, summary, signup).
    path("", include("goals.urls")),
]
