# People & Phone OSINT Framework

## 1. Project Overview

The People & Phone OSINT Framework is a Python-based academic project demonstrating selected Open-Source Intelligence (OSINT) techniques using phone-number metadata and public username searches.

All identity information used for testing is fictional and synthetic.

## 2. Project Objectives

- Research and compare 20 OSINT tools.
- Integrate selected tools into a Python application.
- Analyze phone-number metadata.
- Search usernames across supported public websites.
- Generate structured Excel reports.
- Demonstrate responsible and ethical OSINT practices.

## 3. Integrated Tools

### Python Phone Numbers Library

Used for:
- Phone-number validity and possibility checks.
- International and national number formatting.
- Country or region metadata.
- Carrier metadata.
- Associated time zones.

### Maigret

Used for:
- Searching usernames across supported websites.
- Identifying possible public profile matches.
- Exporting search results in JSON format.

**Note:** A possible username match does not prove identity or account ownership.

## 4. Project Structure

- `main.py` – Main application.
- `modules/` – Phone, username, identity, and report modules.
- `research/` – OSINT tools inventory and comparison matrix.
- `documentation/` – Project documentation.
- `reports/` – Generated Excel and JSON reports.
- `requirements.txt` – Main Python dependencies.

## 5. Installation

Create and activate a Python virtual environment, then install the main dependencies:

```bash
pip install -r requirements.txt
```

Maigret is maintained in a separate Python 3.13 virtual environment named `maigret_env`.

## 6. Running the Application

Run the main application from the project root:

```powershell
.\venv\Scripts\python.exe main.py
```

The application performs phone-number analysis, username searching, synthetic identity demonstration, and Excel report generation.

## 7. Output Reports

- `People_Phone_OSINT_Report.xlsx`
- Maigret JSON reports in `reports/maigret/`

## 8. Ethical Considerations

- Testing uses fictional identities and consent-based test inputs.
- No unauthorized access is performed.
- Public username matches are not proof of identity.
- Phone metadata does not establish subscriber ownership.
- Sensitive personal information is not inferred about real individuals.
- Generated reports must be reviewed and sanitized before sharing.

## 9. Technologies

- Python 3.13
- OpenPyXL
- Python Phone Numbers Library
- Maigret
- JSON

## 10. Project Status

Phone metadata analysis, username analysis, and Excel report generation have been integrated and tested successfully. The project also includes research and comparison of 20 OSINT tools.