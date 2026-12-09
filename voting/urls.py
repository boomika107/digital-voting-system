
from django.urls import path
from . import views

app_name = "voting"

urlpatterns = [
    path("vote/<int:candidate_id>/", views.cast_vote, name="cast_vote"),

    path("results/<int:election_id>/", views.election_results, name="election_results"),

    path("admin-dashboard/", views.admin_dashboard, name="admin_dashboard"),

    path("manage-voters/", views.manage_voters, name="manage_voters"),

    path(
        "update-voter/<int:voter_id>/",
        views.update_voter_status,
        name="update_voter_status"
    ),

    path(
        "manage-elections/",
        views.manage_elections,
        name="manage_elections"
    ),

    path(
        "edit-election/<int:election_id>/",
        views.edit_election,
        name="edit_election"
    ),

    path(
        "update-election-status/<int:election_id>/",
        views.update_election_status,
        name="update_election_status"
    ),

    path(
        "manage-candidates/",
        views.manage_candidates,
        name="manage_candidates"
    ),

    path(
        "edit-candidate/<int:candidate_id>/",
        views.edit_candidate,
        name="edit_candidate"
    ),

    path(
        "delete-candidate/<int:candidate_id>/",
        views.delete_candidate,
        name="delete_candidate"
    ),

    path(
        "ai-anomaly-dashboard/",
        views.ai_anomaly_dashboard,
        name="ai_anomaly_dashboard"
    ),

    path(
        "audit-logs/",
        views.audit_logs,
        name="audit_logs"
    ),
]
