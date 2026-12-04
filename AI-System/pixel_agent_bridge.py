
from pathlib import Path
from datetime import datetime
import json
import urllib.request
import uuid

# FOLDERS
PROJECT_DIR = Path(__file__).resolve().parent
OUTPUT_DIR = PROJECT_DIR / "outputs"
OUTPUT_DIR.mkdir(exist_ok=True)

# PIXEL AGENT SERVER
PIXEL_FOLDER = Path.home() / ".pixel-agents"
SERVER_FILE = next(
    (p for p in [PIXEL_FOLDER / "server.json", PIXEL_FOLDER / "server"] if p.exists()),
    None
)

ROLES = [
    "Manager",
    "Researcher",
    "Generator",
    "Writer",
    "Checker",
    "Pixel-Agent",
]


def send_event(session_id, event_name, **details):
    if SERVER_FILE is None:
        raise FileNotFoundError("Pixel Agent server information not found.")

    server = json.loads(SERVER_FILE.read_text(encoding="utf-8"))
    port = server["port"]
    token = server.get("authToken") or server.get("token")

    if not token:
        raise ValueError("Pixel Agent authentication token not found.")

    payload = {
        "session_id": session_id,
        "hook_event_name": event_name,
        "cwd": PROJECT_DIR.as_posix(),
        **details,
    }

    request = urllib.request.Request(
        f"http://127.0.0.1:{port}/api/hooks/claude",
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json",
        },
        method="POST",
    )

    with urllib.request.urlopen(request, timeout=10) as response:
        return response.status


def create_reports(task):
    date = datetime.now().strftime("%Y-%m-%d %H:%M")

    employees = {
        "Manager": f"""# PROJECT PLAN

Assignment: {task}

1. Define the project objectives.
2. Organize the required activities.
3. Assign responsibilities to team members.
4. Establish a project timeline.
5. Monitor progress and completion.

Expected result: An organized project plan.
""",

        "Researcher": f"""# RESEARCH REPORT

Assignment: {task}

Research activities:
1. Identify the main project problem.
2. Gather relevant information.
3. Identify the target users.
4. List project requirements.
5. Identify possible challenges.

Expected result: A research and requirements summary.
""",

        "Generator": f"""# IDEAS AND SOLUTIONS

Assignment: {task}

Proposed activities:
1. Generate possible solutions.
2. Identify useful features.
3. Suggest ways to improve efficiency.
4. Compare possible approaches.
5. Recommend a suitable solution.

Expected result: A list of project ideas and solutions.
""",

        "Writer": f"""# PROJECT PROPOSAL

Assignment: {task}

Introduction:
This project aims to address the needs described in the assignment.

Objectives:
- Define the purpose of the project.
- Describe the proposed solution.
- Explain the expected benefits.

Conclusion:
The proposed project should be developed according to its objectives and requirements.

Expected result: A written project proposal.
""",

        "Checker": f"""# QUALITY REVIEW

Assignment: {task}

Review checklist:
- Are the project objectives clear?
- Are the requirements identified?
- Are the proposed solutions practical?
- Are there possible risks?
- Is the proposal complete?

Expected result: A quality review and list of improvements.
""",

        "Pixel-Agent": f"""# VISUAL DESIGN PLAN

Assignment: {task}

Suggested visual elements:
1. A main office dashboard.
2. Employee work areas.
3. Task progress indicators.
4. Project status display.
5. Organized navigation.

Expected result: A visual design plan for the project.
""",
    }

    print("\n===== AI OFFICE WORKFLOW STARTED =====")

    for role, work in employees.items():
        print(f"Starting {role}...")

        session_id = str(uuid.uuid4())

        send_event(session_id, "SessionStart", source="startup")
        send_event(
            session_id,
            "PreToolUse",
            tool_name="Bash",
            tool_input={"command": f"Running {role} report task"},
        )

        report = f"""# {role} REPORT

Date: {date}

{work}

Status: Completed
"""

        filename = OUTPUT_DIR / f"{role.lower()}-report.md"
        filename.write_text(report, encoding="utf-8")

        send_event(session_id, "PostToolUse")
        send_event(session_id, "Stop")

        print(f"{role}: Report generated.")

    summary = f"""AI OFFICE SUMMARY

Date: {date}
Assignment: {task}
Employees: 6
Different reports generated: 6
Status: Completed
"""

    (OUTPUT_DIR / "office-summary.txt").write_text(
        summary, encoding="utf-8"
    )

    print("\nALL SIX REPORTS AND THE OFFICE SUMMARY GENERATED.")
    print(f"Saved in: {OUTPUT_DIR}")


if __name__ == "__main__":
    print("===== AI OFFICE SYSTEM =====")
    assignment = input("Enter your project assignment:\n> ").strip()

    if assignment:
        try:
            create_reports(assignment)
        except Exception as error:
            print("\nERROR:")
            print(error)
    else:
        print("Please enter an assignment.")
