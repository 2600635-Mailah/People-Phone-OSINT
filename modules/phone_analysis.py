
import phonenumbers
from phonenumbers import geocoder, carrier, timezone


def analyze_phone_number(phone_number):

    try:
        number = phonenumbers.parse(phone_number, None)

        result = {
            "Input Number": phone_number,
            "Possible Number": phonenumbers.is_possible_number(number),
            "Valid Number": phonenumbers.is_valid_number(number),
            "International Format": phonenumbers.format_number(
                number,
                phonenumbers.PhoneNumberFormat.INTERNATIONAL
            ),
            "National Format": phonenumbers.format_number(
                number,
                phonenumbers.PhoneNumberFormat.NATIONAL
            ),
            "Country/Region": geocoder.description_for_number(
                number, "en"
            ),
            "Carrier Metadata": carrier.name_for_number(
                number, "en"
            ),
            "Time Zones": ", ".join(
                timezone.time_zones_for_number(number)
            )
        }

        return result

    except phonenumbers.NumberParseException as error:
        return {"Error": str(error)}



try:
    from .report_generator import export_to_excel
except ImportError:
    from report_generator import export_to_excel