
from modules.phone_analysis import analyze_phone_number
from modules.username_analysis import analyze_username
from modules.identity_profile import collect_test_identity
from modules.report_generator import export_to_excel


def main():

    print("\n===================================")
    print("       PEOPLE & PHONE OSINT")
    print("===================================")

    # Phone analysis
    phone = input("\nEnter phone number with country code: ")

    print("\nAnalyzing phone number...")
    phone_results = analyze_phone_number(phone)

    # Username analysis
    username = input("\nEnter test username: ")

    print("\nAnalyzing username with Maigret...")
    username_results = analyze_username(username)

    # Synthetic identity
    identity_results = collect_test_identity()

    # Generate Excel report
    print("\nGenerating Excel report...")

    export_to_excel(
        phone_results=phone_results,
        username_results=username_results,
        identity_results=identity_results
    )

    print("\nAll analyses completed successfully!")


if __name__ == "__main__":
    main()
