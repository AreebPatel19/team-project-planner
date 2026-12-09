import json
from django.http import HttpResponse
from django.views.decorators.csrf import csrf_exempt
from planner_impl import UserManager, TeamManager, ProjectBoardManager

user_mgr = UserManager()
team_mgr = TeamManager()
board_mgr = ProjectBoardManager()


def handle_api_call(func, request, needs_body=True):
    try:
        if needs_body:
            req_body = request.body.decode("utf-8")
            result = func(req_body)
        else:
            result = func()
        return HttpResponse(result, content_type="application/json", status=200)
    except ValueError as err:
        error_res = json.dumps({"error": str(err)})
        return HttpResponse(error_res, content_type="application/json", status=400)
    except Exception as err:
        error_res = json.dumps({"error": "Internal error: " + str(err)})
        return HttpResponse(error_res, content_type="application/json", status=500)


# --- User APIs ---
@csrf_exempt
def create_user(request):
    return handle_api_call(user_mgr.create_user, request)

@csrf_exempt
def list_users(request):
    return handle_api_call(user_mgr.list_users, request, needs_body=False)

@csrf_exempt
def describe_user(request):
    return handle_api_call(user_mgr.describe_user, request)

@csrf_exempt
def update_user(request):
    return handle_api_call(user_mgr.update_user, request)

@csrf_exempt
def get_user_teams(request):
    return handle_api_call(user_mgr.get_user_teams, request)


# --- Team APIs ---
@csrf_exempt
def create_team(request):
    return handle_api_call(team_mgr.create_team, request)

@csrf_exempt
def list_teams(request):
    return handle_api_call(team_mgr.list_teams, request, needs_body=False)

@csrf_exempt
def describe_team(request):
    return handle_api_call(team_mgr.describe_team, request)

@csrf_exempt
def update_team(request):
    return handle_api_call(team_mgr.update_team, request)

@csrf_exempt
def add_users_to_team(request):
    return handle_api_call(team_mgr.add_users_to_team, request)

@csrf_exempt
def remove_users_from_team(request):
    return handle_api_call(team_mgr.remove_users_from_team, request)

@csrf_exempt
def list_team_users(request):
    return handle_api_call(team_mgr.list_team_users, request)


# --- Project Board APIs ---
@csrf_exempt
def create_board(request):
    return handle_api_call(board_mgr.create_board, request)

@csrf_exempt
def close_board(request):
    return handle_api_call(board_mgr.close_board, request)

@csrf_exempt
def add_task(request):
    return handle_api_call(board_mgr.add_task, request)

@csrf_exempt
def update_task_status(request):
    return handle_api_call(board_mgr.update_task_status, request)

@csrf_exempt
def list_boards(request):
    return handle_api_call(board_mgr.list_boards, request)

@csrf_exempt
def export_board(request):
    return handle_api_call(board_mgr.export_board, request)