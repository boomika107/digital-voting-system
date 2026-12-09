
from django.urls import path
from . import views

app_name = "accounts"


urlpatterns = [
    path("register/", views.register_voter, name="register"),
    path("login/", views.voter_login, name="login"),
    path("dashboard/", views.voter_dashboard, name="voter_dashboard"),
    path("voting-history/", views.voting_history, name="voting_history"),
    path("logout/", views.voter_logout, name="logout"),
]