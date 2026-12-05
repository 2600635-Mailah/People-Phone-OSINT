
import subprocess
import os
import json

def analyze_username(username):

    print("\n========== USERNAME OSINT ==========")

    project_folder = os.path.dirname(
        os.path.dirname(os.path.abspath(__file__))
    )

    maigret_python = os.path.join(
        project_folder, "maigret_env", "Scripts", "python.exe"
    )

    report_folder = os.path.join(
        project_folder, "reports", "maigret"
    )

    os.makedirs(report_folder, exist_ok=True)

    report_file = os.path.join(
        report_folder,
        f"report_{username}_ndjson.json"
    )

    command = [
        maigret_python,
        "-m", "maigret",
        username,
        "-J", "ndjson",
        "-fo", report_folder,
        "--no-color",
        "--no-progressbar",
        "--timeout", "10"
    ]

    try:
        result = subprocess.run(
            command,
            capture_output=True,
            text=True,
            timeout=300
        )

        print(result.stdout)

        if not os.path.exists(report_file):
            print(result.stderr)
            return {
                "Username": username,
                "Tool": "Maigret",
                "Error": "JSON report not generated"
            }

        with open(report_file, "r", encoding="utf-8") as file:
            report_data = json.load(file)

        return {
            "Username": username,
            "Tool": "Maigret",
            "JSON Report": report_file,
            "Results": json.dumps(report_data, ensure_ascii=False)
        }

    except subprocess.TimeoutExpired:
        return {
            "Username": username,
            "Tool": "Maigret",
            "Error": "Search timed out"
        }


if __name__ == "__main__":

    username = input("Enter test username: ")

    results = analyze_username(username)

    print("\n========== FINAL RESULTS ==========")

    for key, value in results.items():
        print(f"{key}: {value}")
