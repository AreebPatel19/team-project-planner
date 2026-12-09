import json
import os
import time
import secrets
from datetime import datetime, timezone
from user_base import UserBase
from team_base import TeamBase
from project_board_base import ProjectBoardBase

class UserManager(UserBase):
    def __init__(self):
        self.db_path = "db/users/"
        self.teams_path = "db/teams/"
        os.makedirs(self.db_path, exist_ok=True)

    def create_user(self, request: str) -> str:
        try:
            sample_data = json.loads(request)
        except Exception:
            raise ValueError("Invalid JSON input")

        name = sample_data.get("name")
        display_name = sample_data.get("display_name")

        if not name or not isinstance(name, str) or not name.strip():
            raise ValueError("User name is required")
        if not display_name or not isinstance(display_name, str) or not display_name.strip():
            raise ValueError("Display name is required")

        name = name.strip()
        display_name = display_name.strip()

        if len(name) > 64:
            raise ValueError("User name cannot exceed 64 characters")
        if len(display_name) > 64:
            raise ValueError("Display name cannot exceed 64 characters")

        # check if username already exists
        for filename in os.listdir(self.db_path):
            if filename.endswith(".json"):
                with open(os.path.join(self.db_path, filename), "r") as f:
                    existing_user = json.load(f)
                    if existing_user.get("name") == name:
                        raise ValueError(f"User with name '{name}' already exists")

        tstamp = int(time.time() * 1000)
        random_entropy = secrets.token_hex(3)
        user_id = "usr_" + str(tstamp) + "_" + str(random_entropy)
        curr_time = datetime.now(timezone.utc).isoformat()

        user_record = {
            "id": user_id,
            "name": name,
            "display_name": display_name,
            "curr_time": curr_time
        }

        file_path = os.path.join(self.db_path, user_id + ".json")
        with open(file_path, "w") as file:
            json.dump(user_record, file, indent=4)

        return json.dumps({"id": user_id})

    def list_users(self) -> str:
        users = []
        if not os.path.exists(self.db_path):
            return json.dumps(users)

        filenames = sorted(os.listdir(self.db_path))
        for filename in filenames:
            if filename.endswith(".json"):
                file_path = os.path.join(self.db_path, filename)
                with open(file_path, "r") as file:
                    user_data = json.load(file)
                users.append({
                    "name": user_data.get("name"),
                    "display_name": user_data.get("display_name"),
                    "creation_time": user_data.get("curr_time")
                })

        return json.dumps(users)

    def describe_user(self, request: str) -> str:
        try:
            req_data = json.loads(request)
        except Exception:
            raise ValueError("Invalid JSON input")

        user_id = req_data.get("id")
        if not user_id or not isinstance(user_id, str):
            raise ValueError("Valid user id is required")

        file_path = os.path.join(self.db_path, user_id + ".json")
        if not os.path.exists(file_path):
            raise ValueError(f"User '{user_id}' not found")

        with open(file_path, "r") as file:
            user_data = json.load(file)

        result = {
            "name": user_data.get("name"),
            "description": user_data.get("display_name"),
            "creation_time": user_data.get("curr_time")
        }
        return json.dumps(result)

    def update_user(self, request: str) -> str:
        try:
            req_data = json.loads(request)
        except Exception:
            raise ValueError("Invalid JSON input")

        user_id = req_data.get("id")
        updated_info = req_data.get("user")

        if not user_id or not isinstance(user_id, str):
            raise ValueError("Valid user id is required")
        if not updated_info or not isinstance(updated_info, dict):
            raise ValueError("User update details are required")

        file_path = os.path.join(self.db_path, user_id + ".json")
        if not os.path.exists(file_path):
            raise ValueError(f"User '{user_id}' not found")

        with open(file_path, "r") as file:
            user_data = json.load(file)

        # constraint: user name cannot be updated
        new_name = updated_info.get("name")
        if new_name is not None and new_name.strip() != user_data.get("name"):
            raise ValueError("User name cannot be updated")

        new_display_name = updated_info.get("display_name")
        if new_display_name is not None:
            if not isinstance(new_display_name, str) or not new_display_name.strip():
                raise ValueError("Display name must be a non-empty string")
            new_display_name = new_display_name.strip()
            if len(new_display_name) > 128:
                raise ValueError("Display name cannot exceed 128 characters")
            user_data["display_name"] = new_display_name

        with open(file_path, "w") as file:
            json.dump(user_data, file, indent=4)

        return json.dumps({"status": "success", "id": user_id})

    def get_user_teams(self, request: str) -> str:
        try:
            req_data = json.loads(request)
        except Exception:
            raise ValueError("Invalid JSON input")

        user_id = req_data.get("id")
        if not user_id or not isinstance(user_id, str):
            raise ValueError("Valid user id is required")

        user_file = os.path.join(self.db_path, user_id + ".json")
        if not os.path.exists(user_file):
            raise ValueError(f"User '{user_id}' not found")

        user_teams = []
        if not os.path.exists(self.teams_path):
            return json.dumps(user_teams)

        for filename in sorted(os.listdir(self.teams_path)):
            if filename.endswith(".json"):
                team_file = os.path.join(self.teams_path, filename)
                with open(team_file, "r") as file:
                    team_data = json.load(file)
                if user_id in team_data.get("users", []):
                    user_teams.append({
                        "name": team_data.get("name"),
                        "description": team_data.get("description"),
                        "creation_time": team_data.get("creation_time")
                    })

        return json.dumps(user_teams)


class TeamManager(TeamBase):
    def __init__(self):
        self.teams_path = "db/teams/"
        self.users_path = "db/users/"
        os.makedirs(self.teams_path, exist_ok=True)
        os.makedirs(self.users_path, exist_ok=True)

    def create_team(self, request: str) -> str:
        try:
            sample_data = json.loads(request)
        except Exception:
            raise ValueError("Invalid JSON input")

        name = sample_data.get("name")
        description = sample_data.get("description", "")
        admin_id = sample_data.get("admin")

        if not name or not isinstance(name, str) or not name.strip():
            raise ValueError("Team name is required")
        if not isinstance(description, str):
            raise ValueError("Description must be a string")
        if not admin_id or not isinstance(admin_id, str):
            raise ValueError("Admin user id is required")

        name = name.strip()
        description = description.strip()

        if len(name) > 64:
            raise ValueError("Team name cannot exceed 64 characters")
        if len(description) > 128:
            raise ValueError("Description cannot exceed 128 characters")

        # verify admin exists
        admin_file_path = os.path.join(self.users_path, admin_id + ".json")
        if not os.path.exists(admin_file_path):
            raise ValueError(f"Admin user '{admin_id}' does not exist")

        # check unique team name
        for filename in os.listdir(self.teams_path):
            if filename.endswith(".json"):
                with open(os.path.join(self.teams_path, filename), "r") as f:
                    existing_team = json.load(f)
                    if existing_team.get("name") == name:
                        raise ValueError(f"Team with name '{name}' already exists")

        tstamp = int(time.time() * 1000)
        random_entropy = secrets.token_hex(3)
        team_id = "team_" + str(tstamp) + "_" + str(random_entropy)
        curr_time = datetime.now(timezone.utc).isoformat()

        team_record = {
            "id": team_id,
            "name": name,
            "description": description,
            "admin": admin_id,
            "users": [admin_id],
            "creation_time": curr_time
        }

        new_team_path = os.path.join(self.teams_path, team_id + ".json")
        with open(new_team_path, "w") as file:
            json.dump(team_record, file, indent=4)

        return json.dumps({"id": team_id})

    def add_users_to_team(self, request: str) -> str:
        try:
            sample_data = json.loads(request)
        except Exception:
            raise ValueError("Invalid JSON input")

        team_id = sample_data.get("id")
        users_to_add = sample_data.get("users")

        if not team_id or not isinstance(team_id, str):
            raise ValueError("Valid team id is required")
        if not isinstance(users_to_add, list):
            raise ValueError("Users must be a list of user ids")

        file_path = os.path.join(self.teams_path, team_id + ".json")
        if not os.path.exists(file_path):
            raise ValueError(f"Team '{team_id}' not found")

        with open(file_path, "r") as file:
            team_data = json.load(file)

        # verify every user exists before modifying team
        for user_id in users_to_add:
            user_file = os.path.join(self.users_path, str(user_id) + ".json")
            if not os.path.exists(user_file):
                raise ValueError(f"User '{user_id}' does not exist")

        current_members = team_data.get("users", [])
        updated_members = list(current_members)

        for user_id in users_to_add:
            if user_id not in updated_members:
                updated_members.append(user_id)

        # constraint: cap max users in team to 50
        if len(updated_members) > 50:
            raise ValueError("A team cannot have more than 50 users")

        team_data["users"] = updated_members

        with open(file_path, "w") as file:
            json.dump(team_data, file, indent=4)

        return json.dumps({"status": "success", "users": updated_members})

class ProjectBoardManager(ProjectBoardBase):
    def __init__(self):
        self.boards_path = "db/boards/"
        self.tasks_path = "db/tasks/"
        self.teams_path = "db/teams/"
        self.users_path = "db/users/"
        self.out_path = "out/"
        os.makedirs(self.boards_path, exist_ok=True)
        os.makedirs(self.tasks_path, exist_ok=True)
        os.makedirs(self.out_path, exist_ok=True)

    def create_board(self, request: str) -> str:
        try:
            req_data = json.loads(request)
        except Exception:
            raise ValueError("Invalid JSON input")

        name = req_data.get("name")
        description = req_data.get("description", "")
        team_id = req_data.get("team_id")
        creation_time = req_data.get("creation_time")

        if not name or not isinstance(name, str) or not name.strip():
            raise ValueError("Board name is required")
        if not isinstance(description, str):
            raise ValueError("Description must be a string")
        if not team_id or not isinstance(team_id, str):
            raise ValueError("Valid team id is required")

        name = name.strip()
        description = description.strip()

        if len(name) > 64:
            raise ValueError("Board name cannot exceed 64 characters")
        if len(description) > 128:
            raise ValueError("Description cannot exceed 128 characters")

        # verify team exists
        team_file = os.path.join(self.teams_path, team_id + ".json")
        if not os.path.exists(team_file):
            raise ValueError("Team not found: " + team_id)

        # constraint: board name must be unique for a team
        for filename in os.listdir(self.boards_path):
            if filename.endswith(".json"):
                with open(os.path.join(self.boards_path, filename), "r") as f:
                    existing_board = json.load(f)
                    if existing_board.get("team_id") == team_id and existing_board.get("name") == name:
                        raise ValueError("Board with name '" + name + "' already exists for this team")

        tstamp = int(time.time() * 1000)
        random_entropy = secrets.token_hex(3)
        board_id = "board_" + str(tstamp) + "_" + str(random_entropy)

        if not creation_time:
            creation_time = datetime.now(timezone.utc).isoformat()

        board_record = {
            "id": board_id,
            "name": name,
            "description": description,
            "team_id": team_id,
            "status": "OPEN",
            "tasks": [],
            "creation_time": creation_time,
            "end_time": None
        }

        file_path = os.path.join(self.boards_path, board_id + ".json")
        with open(file_path, "w") as file:
            json.dump(board_record, file, indent=4)

        return json.dumps({"id": board_id})

    def close_board(self, request: str) -> str:
        try:
            req_data = json.loads(request)
        except Exception:
            raise ValueError("Invalid JSON input")

        board_id = req_data.get("id")
        if not board_id or not isinstance(board_id, str):
            raise ValueError("Valid board id is required")

        file_path = os.path.join(self.boards_path, board_id + ".json")
        if not os.path.exists(file_path):
            raise ValueError("Board not found: " + board_id)

        with open(file_path, "r") as file:
            board_data = json.load(file)

        if board_data.get("status") == "CLOSED":
            raise ValueError("Board is already closed")

        # constraint: can only close boards with all tasks marked as COMPLETE
        for task_id in board_data.get("tasks", []):
            task_file = os.path.join(self.tasks_path, task_id + ".json")
            if os.path.exists(task_file):
                with open(task_file, "r") as tf:
                    task_data = json.load(tf)
                if task_data.get("status") != "COMPLETE":
                    raise ValueError("Cannot close board. Task '" + str(task_data.get("title")) + "' is not COMPLETE")

        board_data["status"] = "CLOSED"
        board_data["end_time"] = datetime.now(timezone.utc).isoformat()

        with open(file_path, "w") as file:
            json.dump(board_data, file, indent=4)

        return json.dumps({"status": "CLOSED", "id": board_id})

    def add_task(self, request: str) -> str:
        try:
            req_data = json.loads(request)
        except Exception:
            raise ValueError("Invalid JSON input")

        title = req_data.get("title")
        description = req_data.get("description", "")
        user_id = req_data.get("user_id")
        board_id = req_data.get("board_id")
        creation_time = req_data.get("creation_time")

        if not title or not isinstance(title, str) or not title.strip():
            raise ValueError("Task title is required")
        if not isinstance(description, str):
            raise ValueError("Description must be a string")
        if not user_id or not isinstance(user_id, str):
            raise ValueError("Valid user id is required")
        if not board_id or not isinstance(board_id, str):
            raise ValueError("Valid board id is required")

        title = title.strip()
        description = description.strip()

        if len(title) > 64:
            raise ValueError("Task title cannot exceed 64 characters")
        if len(description) > 128:
            raise ValueError("Description cannot exceed 128 characters")

        # verify board exists and is OPEN
        board_file = os.path.join(self.boards_path, board_id + ".json")
        if not os.path.exists(board_file):
            raise ValueError("Board not found: " + board_id)

        with open(board_file, "r") as bf:
            board_data = json.load(bf)

        if board_data.get("status") != "OPEN":
            raise ValueError("Cannot add task to a CLOSED board")

        # verify user exists and belongs to the board's team
        user_file = os.path.join(self.users_path, user_id + ".json")
        if not os.path.exists(user_file):
            raise ValueError("User not found: " + user_id)

        team_id = board_data.get("team_id")
        team_file = os.path.join(self.teams_path, team_id + ".json")
        if os.path.exists(team_file):
            with open(team_file, "r") as tf:
                team_data = json.load(tf)
            if user_id not in team_data.get("users", []):
                raise ValueError("User is not a member of the team owning this board")

        # constraint: task title must be unique for a board
        for existing_tid in board_data.get("tasks", []):
            existing_tfile = os.path.join(self.tasks_path, existing_tid + ".json")
            if os.path.exists(existing_tfile):
                with open(existing_tfile, "r") as etf:
                    existing_task = json.load(etf)
                if existing_task.get("title") == title:
                    raise ValueError("Task with title '" + title + "' already exists on this board")

        tstamp = int(time.time() * 1000)
        random_entropy = secrets.token_hex(3)
        task_id = "task_" + str(tstamp) + "_" + str(random_entropy)

        if not creation_time:
            creation_time = datetime.now(timezone.utc).isoformat()

        task_record = {
            "id": task_id,
            "title": title,
            "description": description,
            "user_id": user_id,
            "board_id": board_id,
            "status": "OPEN",
            "creation_time": creation_time
        }

        task_file = os.path.join(self.tasks_path, task_id + ".json")
        with open(task_file, "w") as file:
            json.dump(task_record, file, indent=4)

        # link task to board
        board_tasks = board_data.get("tasks", [])
        board_tasks.append(task_id)
        board_data["tasks"] = board_tasks

        with open(board_file, "w") as bf:
            json.dump(board_data, bf, indent=4)

        return json.dumps({"id": task_id})

    def update_task_status(self, request: str) -> str:
        try:
            req_data = json.loads(request)
        except Exception:
            raise ValueError("Invalid JSON input")

        task_id = req_data.get("id")
        new_status = req_data.get("status")

        if not task_id or not isinstance(task_id, str):
            raise ValueError("Valid task id is required")

        valid_statuses = ["OPEN", "IN_PROGRESS", "COMPLETE"]
        if new_status not in valid_statuses:
            raise ValueError("Invalid status. Must be OPEN, IN_PROGRESS, or COMPLETE")

        task_file = os.path.join(self.tasks_path, task_id + ".json")
        if not os.path.exists(task_file):
            raise ValueError("Task not found: " + task_id)

        with open(task_file, "r") as file:
            task_data = json.load(file)

        # check if parent board is still OPEN
        board_id = task_data.get("board_id")
        board_file = os.path.join(self.boards_path, board_id + ".json")
        if os.path.exists(board_file):
            with open(board_file, "r") as bf:
                board_data = json.load(bf)
            if board_data.get("status") == "CLOSED":
                raise ValueError("Cannot update task status on a CLOSED board")

        task_data["status"] = new_status

        with open(task_file, "w") as file:
            json.dump(task_data, file, indent=4)

        return json.dumps({"id": task_id, "status": new_status})

    def list_boards(self, request: str) -> str:
        try:
            req_data = json.loads(request)
        except Exception:
            raise ValueError("Invalid JSON input")

        team_id = req_data.get("id")
        if not team_id or not isinstance(team_id, str):
            raise ValueError("Valid team id is required")

        team_file = os.path.join(self.teams_path, team_id + ".json")
        if not os.path.exists(team_file):
            raise ValueError("Team not found: " + team_id)

        open_boards = []
        if not os.path.exists(self.boards_path):
            return json.dumps(open_boards)

        for filename in sorted(os.listdir(self.boards_path)):
            if filename.endswith(".json"):
                with open(os.path.join(self.boards_path, filename), "r") as file:
                    board_data = json.load(file)
                if board_data.get("team_id") == team_id and board_data.get("status") == "OPEN":
                    open_boards.append({
                        "id": board_data.get("id"),
                        "name": board_data.get("name")
                    })

        return json.dumps(open_boards)

    def export_board(self, request: str) -> str:
        try:
            req_data = json.loads(request)
        except Exception:
            raise ValueError("Invalid JSON input")

        board_id = req_data.get("id")
        if not board_id or not isinstance(board_id, str):
            raise ValueError("Valid board id is required")

        board_file = os.path.join(self.boards_path, board_id + ".json")
        if not os.path.exists(board_file):
            raise ValueError("Board not found: " + board_id)

        with open(board_file, "r") as bf:
            board_data = json.load(bf)

        # fetch team name
        team_name = board_data.get("team_id")
        team_file = os.path.join(self.teams_path, str(board_data.get("team_id")) + ".json")
        if os.path.exists(team_file):
            with open(team_file, "r") as tf:
                team_data = json.load(tf)
                team_name = team_data.get("name")

        # collect tasks and status counts
        tasks_list = []
        open_count = 0
        in_prog_count = 0
        comp_count = 0

        for task_id in board_data.get("tasks", []):
            task_file = os.path.join(self.tasks_path, task_id + ".json")
            if os.path.exists(task_file):
                with open(task_file, "r") as tf:
                    t_data = json.load(tf)

                # fetch assignee display name
                assignee_name = t_data.get("user_id")
                u_file = os.path.join(self.users_path, str(t_data.get("user_id")) + ".json")
                if os.path.exists(u_file):
                    with open(u_file, "r") as uf:
                        u_data = json.load(uf)
                        assignee_name = u_data.get("display_name")

                status = t_data.get("status")
                if status == "OPEN":
                    open_count += 1
                elif status == "IN_PROGRESS":
                    in_prog_count += 1
                elif status == "COMPLETE":
                    comp_count += 1

                tasks_list.append({
                    "title": t_data.get("title"),
                    "description": t_data.get("description"),
                    "status": status,
                    "assignee": assignee_name,
                    "creation_time": t_data.get("creation_time")
                })

        # build clean text report
        lines = []
        lines.append("============================================================")
        lines.append("PROJECT BOARD REPORT: " + str(board_data.get("name")))
        lines.append("============================================================")
        lines.append("Board ID    : " + str(board_data.get("id")))
        lines.append("Team        : " + str(team_name))
        lines.append("Description : " + str(board_data.get("description")))
        lines.append("Status      : " + str(board_data.get("status")))
        lines.append("Created At  : " + str(board_data.get("creation_time")))
        if board_data.get("end_time"):
            lines.append("Closed At   : " + str(board_data.get("end_time")))
        lines.append("------------------------------------------------------------")
        lines.append("TASK SUMMARY -> Total: " + str(len(tasks_list)) + " | OPEN: " + str(open_count) + " | IN_PROGRESS: " + str(in_prog_count) + " | COMPLETE: " + str(comp_count))
        lines.append("------------------------------------------------------------")

        if len(tasks_list) == 0:
            lines.append("No tasks added to this board yet.")
        else:
            count = 1
            for t in tasks_list:
                lines.append(str(count) + ". [" + str(t["status"]) + "] " + str(t["title"]))
                lines.append("   Assignee    : " + str(t["assignee"]))
                lines.append("   Description : " + str(t["description"]))
                lines.append("   Created At  : " + str(t["creation_time"]))
                lines.append("")
                count += 1

        lines.append("============================================================")

        out_filename = "board_" + str(board_id) + ".txt"
        out_file_path = os.path.join(self.out_path, out_filename)
        with open(out_file_path, "w") as out_f:
            out_f.write("\n".join(lines))

        return json.dumps({"out_file": out_filename})

if __name__ == "__main__":
    user_mgr = UserManager()
    team_mgr = TeamManager()
    board_mgr = ProjectBoardManager()

    # 1. Create users and team
    u1 = json.loads(user_mgr.create_user(json.dumps({"name": "areeb_admin", "display_name": "Areeb Admin"})))["id"]
    u2 = json.loads(user_mgr.create_user(json.dumps({"name": "john_dev", "display_name": "John Doe"})))["id"]

    t_id = json.loads(team_mgr.create_team(json.dumps({
        "name": "Core Backend",
        "description": "Handles APIs",
        "admin": u1
    })))["id"]
    team_mgr.add_users_to_team(json.dumps({"id": t_id, "users": [u2]}))

    # 2. Create a board and list open boards
    b_res = board_mgr.create_board(json.dumps({
        "name": "Sprint 1",
        "description": "Initial release tasks",
        "team_id": t_id
    }))
    b_id = json.loads(b_res)["id"]
    print("Created Board:", b_res)
    print("Open Boards:", board_mgr.list_boards(json.dumps({"id": t_id})))

    # 3. Add a task and update its status
    task_res = board_mgr.add_task(json.dumps({
        "title": "Build APIs",
        "description": "Implement user and team APIs",
        "user_id": u2,
        "board_id": b_id
    }))
    task_id = json.loads(task_res)["id"]
    print("Created Task:", task_res)

    board_mgr.update_task_status(json.dumps({"id": task_id, "status": "IN_PROGRESS"}))
    board_mgr.update_task_status(json.dumps({"id": task_id, "status": "COMPLETE"}))
    print("Task marked COMPLETE")

    # 4. Close board and export it
    close_res = board_mgr.close_board(json.dumps({"id": b_id}))
    print("Closed Board:", close_res)

    export_res = board_mgr.export_board(json.dumps({"id": b_id}))
    print("Exported Board:", export_res)
    print("Check your 'out' folder to see the generated txt file.")