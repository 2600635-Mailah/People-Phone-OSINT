
from modules.phone_analysis import analyze_phone_number
from modules.username_analysis import analyze_username
from modules.identity_profile import collect_test_identity
from modules.domain_analysis import analyze_domain
from modules.virustotal_analysis import analyze_domain_virustotal
from modules.abuseipdb_analysis import analyze_ip_abuseipdb
from modules.censys_analysis import analyze_ip_censys
from modules.otx_analysis import analyze_otx
from modules.report_generator import export_to_excel


def display_banner():
    print("\n" + "=" * 55)
    print("          PEOPLE & PHONE OSINT FRAMEWORK")
    print("             ADVANCED ANALYSIS")
    print("=" * 55)


def display_results(results):
    if results:
        for key, value in results.items():
            print(f"{key}: {value}")


def normalize_domain(domain):
    domain = domain.strip().lower()
    domain = domain.replace("https://", "")
    domain = domain.replace("http://", "")
    domain = domain.split("/")[0].split(":")[0]
    return domain.rstrip(".")


def run_complete_analysis(domain):

    domain = normalize_domain(domain)

    print("\n========== RUNNING COMPLETE ANALYSIS ==========")

    results = {
        "domain_results": {},
        "virustotal_results": {},
        "abuseipdb_results": {},
        "censys_results": {},
        "otx_domain_results": {},
        "otx_ip_results": {}
    }

    # 1. Domain and RDAP Analysis
    print("\n[1] Running Domain and RDAP Analysis...")

    results["domain_results"] = analyze_domain(domain)
    display_results(results["domain_results"])

    resolved_ip = results["domain_results"].get("Resolved IP")

    if not resolved_ip or resolved_ip == "Resolution failed":
        resolved_ip = None

    # 2. VirusTotal
    print("\n[2] Running VirusTotal...")

    results["virustotal_results"] = analyze_domain_virustotal(domain)
    display_results(results["virustotal_results"])

    # 3. AlienVault OTX Domain
    print("\n[3] Running AlienVault OTX Domain Analysis...")

    results["otx_domain_results"] = analyze_otx(domain)
    display_results(results["otx_domain_results"])

    # IP-based analysis
    if resolved_ip:

        print("\nResolved IP Address:", resolved_ip)

        # 4. Censys
        print("\n[4] Running Censys...")

        results["censys_results"] = analyze_ip_censys(resolved_ip)
        display_results(results["censys_results"])

        # 5. AbuseIPDB
        print("\n[5] Running AbuseIPDB...")

        results["abuseipdb_results"] = analyze_ip_abuseipdb(resolved_ip)
        display_results(results["abuseipdb_results"])

        # 6. AlienVault OTX IP
        print("\n[6] Running AlienVault OTX IP Analysis...")

        results["otx_ip_results"] = analyze_otx(resolved_ip)
        display_results(results["otx_ip_results"])

    else:
        print("\nIP-based analysis skipped: no resolved IP.")

    print("\n========== COMPLETE ANALYSIS FINISHED ==========")

    return results


def main():

    phone_results = None
    username_results = None
    identity_results = None
    domain_results = None
    complete_results = None

    while True:

        display_banner()

        print("\nSELECT AN OSINT MODULE")
        print("-" * 55)
        print("1. Phone Number Intelligence")
        print("2. Username Intelligence (Maigret)")
        print("3. Synthetic Identity Profile")
        print("4. Domain and RDAP Intelligence")
        print("5. Complete Domain and IP Analysis")
        print("6. Generate Excel Report")
        print("0. Exit")
        print("-" * 55)

        choice = input("\nEnter your choice: ").strip()

        if choice == "1":

            complete_results = None

            phone = input(
                "\nEnter an authorized test phone number: "
            ).strip()

            phone_results = analyze_phone_number(phone)

            print("\n========== PHONE RESULTS ==========")
            display_results(phone_results)

        elif choice == "2":

            complete_results = None

            username = input(
                "\nEnter a test username: "
            ).strip()

            username_results = analyze_username(username)

            print("\n========== USERNAME RESULTS ==========")
            display_results(username_results)

        elif choice == "3":

            complete_results = None

            identity_results = collect_test_identity()

            print("\n========== SYNTHETIC IDENTITY ==========")
            display_results(identity_results)

        elif choice == "4":

            complete_results = None

            domain = input(
                "\nEnter an authorized test domain: "
            ).strip()

            domain_results = analyze_domain(domain)

            print("\n========== DOMAIN RESULTS ==========")
            display_results(domain_results)

        elif choice == "5":

            domain = input(
                "\nEnter an authorized test domain: "
            ).strip()

            complete_results = run_complete_analysis(domain)

            domain_results = complete_results["domain_results"]

        elif choice == "6":

            if not any([
                phone_results,
                username_results,
                identity_results,
                domain_results,
                complete_results
            ]):

                print("\nNo analysis results available.")
                print("Run an analysis module first.")

            else:

                export_to_excel(
                    phone_results=phone_results,
                    username_results=username_results,
                    identity_results=identity_results,
                    domain_results=domain_results,
                    complete_results=complete_results
                )

        elif choice == "0":

            print("\nExiting OSINT Framework.")
            break

        else:

            print("\nInvalid choice. Please try again.")

        input("\nPress Enter to continue...")


if __name__ == "__main__":
    main()
