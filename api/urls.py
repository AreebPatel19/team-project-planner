from django.urls import path
from . import views

urlpatterns = [
    # User routes
    path("users/create/", views.create_user),
    path("users/list/", views.list_users),
    path("users/describe/", views.describe_user),
    path("users/update/", views.update_user),
    path("users/teams/", views.get_user_teams),

    # Team routes
    path("teams/create/", views.create_team),
    path("teams/list/", views.list_teams),
    path("teams/describe/", views.describe_team),
    path("teams/update/", views.update_team),
    path("teams/add_users/", views.add_users_to_team),
    path("teams/remove_users/", views.remove_users_from_team),
    path("teams/users/", views.list_team_users),

    # Board & Task routes
    path("boards/create/", views.create_board),
    path("boards/close/", views.close_board),
    path("boards/add_task/", views.add_task),
    path("boards/update_task/", views.update_task_status),
    path("boards/list/", views.list_boards),
    path("boards/export/", views.export_board),
]