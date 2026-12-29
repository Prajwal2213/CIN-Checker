"""Validate CIN segments without consulting any record source."""

import re
from datetime import datetime, timedelta, timezone

from app.mappings.loader import CLASSES, STATES

from .models import Issue

IST = timezone(timedelta(hours=5, minutes=30))
MIN_YEAR = 1850


def validate_cin(value: str, *, current_year: int | None = None) -> tuple[list[Issue], list[Issue]]:
    errors: list[Issue] = []
    warnings: list[Issue] = []
    if len(value) != 21:
        errors.append(Issue("CIN_LENGTH", "length", "A CIN must contain 21 characters.", "21 characters", str(len(value))))
        if not re.fullmatch(r"[A-Z0-9]*", value):
            errors.append(Issue("CIN_CHARACTERS", "characters", "A CIN may contain only ASCII letters and digits.", "A–Z and 0–9", value))
        return errors, warnings

    if not re.fullmatch(r"[A-Z0-9]{21}", value):
        errors.append(Issue("CIN_CHARACTERS", "characters", "A CIN may contain only ASCII letters and digits.", "A–Z and 0–9", value))

    listing, industry, state, year, company_class, number = (
        value[0], value[1:6], value[6:8], value[8:12], value[12:15], value[15:21]
    )
    if listing not in {"L", "U"}:
        errors.append(Issue("CIN_LISTING_STATUS", "listing_status", "Position 1 must be L or U.", "L or U", listing))
    if not re.fullmatch(r"[0-9]{5}", industry):
        errors.append(Issue("CIN_INDUSTRY_CODE", "industry_code", "Positions 2–6 must be five digits. Check for letters such as O in place of 0.", "5 digits", industry))
    if not re.fullmatch(r"[A-Z]{2}", state):
        errors.append(Issue("CIN_STATE_CODE", "state", "Positions 7–8 must be two letters.", "2 letters", state))
    elif not STATES.get(state, {}).get("accepted", False):
        warnings.append(Issue("CIN_STATE_UNRECOGNIZED", "state", f"Positions 7–8: {state} is not in the accepted state code list.", "Accepted state code", state))
    if not re.fullmatch(r"[0-9]{4}", year):
        errors.append(Issue("CIN_YEAR", "year", "Positions 9–12 must be a four-digit year.", "4 digits", year))
    elif int(year) < MIN_YEAR:
        errors.append(Issue("CIN_YEAR", "year", f"Positions 9–12 must be {MIN_YEAR} or later.", f"Year ≥ {MIN_YEAR}", year))
    elif int(year) > (current_year if current_year is not None else datetime.now(IST).year):
        errors.append(Issue("CIN_FUTURE_YEAR", "year", "Positions 9–12 cannot be in the future (India Standard Time).", "Current year or earlier", year))
    if not re.fullmatch(r"[A-Z]{3}", company_class):
        errors.append(Issue("CIN_CLASS", "company_class", "Positions 13–15 must be three letters.", "3 letters", company_class))
    elif not CLASSES.get(company_class, {}).get("accepted", False):
        warnings.append(Issue("CIN_CLASS_UNRECOGNIZED", "company_class", f"Positions 13–15: {company_class} is not in the accepted class code list.", "Accepted class code", company_class))
    if not re.fullmatch(r"[0-9]{6}", number):
        errors.append(Issue("CIN_REG_NUMBER", "registration_number", "Positions 16–21 must be six digits.", "6 digits", number))
    elif number == "000000":
        warnings.append(Issue("CIN_ZERO_REG_NUMBER", "registration_number", "Positions 16–21 are all zero. Check the registration number.", None, number))
    return errors, warnings
