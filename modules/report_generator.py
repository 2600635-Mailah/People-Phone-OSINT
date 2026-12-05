
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
import os


def format_sheet(sheet):

    for cell in sheet[1]:
        cell.font = Font(bold=True, color="FFFFFF")
        cell.fill = PatternFill(
            start_color="1F4E78",
            end_color="1F4E78",
            fill_type="solid"
        )
        cell.alignment = Alignment(horizontal="center")

    sheet.column_dimensions["A"].width = 35
    sheet.column_dimensions["B"].width = 65

    sheet.freeze_panes = "A2"


def export_to_excel(
    phone_results=None,
    username_results=None,
    identity_results=None
):

    output_folder = "reports"
    os.makedirs(output_folder, exist_ok=True)

    output_file = os.path.join(
        output_folder,
        "People_Phone_OSINT_Report.xlsx"
    )

    workbook = Workbook()

    # Worksheet 1: Phone Analysis
    phone_sheet = workbook.active
    phone_sheet.title = "Phone Analysis"
    phone_sheet.append(["Field", "Analysis Result"])

    if phone_results:
        for key, value in phone_results.items():
            phone_sheet.append([key, str(value)])

    format_sheet(phone_sheet)

    # Worksheet 2: Username Analysis
    username_sheet = workbook.create_sheet("Username Analysis")
    username_sheet.append(["Field", "Analysis Result"])

    if username_results:
        for key, value in username_results.items():
            username_sheet.append([key, str(value)])

    format_sheet(username_sheet)

    # Worksheet 3: Synthetic Identity
    identity_sheet = workbook.create_sheet("Synthetic Identity")
    identity_sheet.append(["Field", "Test Data"])

    if identity_results:
        for key, value in identity_results.items():
            identity_sheet.append([key, str(value)])

    format_sheet(identity_sheet)

    workbook.save(output_file)

    print("\nExcel report generated successfully!")
    print("File location:", output_file)


if __name__ == "__main__":

    export_to_excel(
        phone_results=None,
        username_results={
            "Username": "osint_test_user_2026",
            "Tool": "Maigret"
        },
        identity_results={
            "Full Name": "Ahmed Test Person",
            "Data Type": "Fictional synthetic data"
        }
    )
