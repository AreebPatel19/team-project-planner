# Team Project Planner Tool

A backend API built with Python and Django for managing users, teams, project boards, and tasks using local JSON file persistence.

## Architecture & Design Choices
- **Separation of Concerns:** Business logic and file persistence live inside `planner_impl.py` (implementing the provided abstract base classes), while Django (`planner_project` and `api`) acts as a thin HTTP routing layer. This keeps the core managers directly testable via Python scripts as well as over HTTP.
- **Structured File Storage (`db/`):** Data is organized into four subdirectories (`db/users/`, `db/teams/`, `db/boards/`, `db/tasks/`), with one JSON file per entity. Separating entity types prevents filename collisions and avoids loading unrelated records into memory.
- **Chronological IDs (`<prefix>_<timestamp_ms>_<hex>`):** IDs combine a millisecond Unix timestamp with 3 bytes of random hex entropy (`secrets.token_hex(3)`). Sorting filenames lexicographically naturally returns records in chronological creation order without needing to parse every file first.
- **Centralized Error Handling:** Validation failures (duplicate names, character limits, missing IDs, invalid state transitions) raise `ValueError` in the core classes, which the Django wrapper cleanly maps to HTTP `400 Bad Request` JSON responses.

## Assumptions & Edge Cases Handled
- **`add_task` `board_id` Field:** Because `ProjectBoardBase.add_task` enforces unique task titles per board and requires the board to be `OPEN`, `add_task` expects `"board_id"` in the input JSON payload alongside `"user_id"`.
- **Team Admin Integrity:** When a team is created, the `admin` is automatically added to the team's `users` list. The admin cannot be removed via `remove_users_from_team` unless ownership is transferred first via `update_team`.
- **Task Assignee Validation:** A task can only be assigned to a valid user who is a member of the team that owns the target board.
- **Board Closure Rules:** A board can only be closed (`status = "CLOSED"`) when every linked task on that board has `status = "COMPLETE"`. Once closed, new tasks cannot be added and existing task statuses cannot be modified.
- **Production Scalability Note:** Listing methods (`list_users`, `list_teams`, `list_boards`) return all matching records to strictly adhere to the base class contracts. In a production system, these endpoints should support pagination (`limit`/`offset` or cursor-based) and indexing.

## Setup & Running Locally
1. **Install dependencies:**
   ```bash
   python -m pip install -r requirements.txt