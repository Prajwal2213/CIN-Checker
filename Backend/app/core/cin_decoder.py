"""Decode the segments of a structurally valid CIN."""

from app.mappings.loader import CLASSES, STATES

from .models import CinDetails, Segment


def decode_cin(value: str) -> CinDetails:
    state, company_class = value[6:8], value[12:15]
    return CinDetails(
        listing_status=Segment(value[0], {"L": "Listed", "U": "Unlisted"}[value[0]]),
        industry_code=value[1:6],
        state=Segment(state, STATES.get(state, {}).get("label", "Unrecognized state code")),
        year=int(value[8:12]),
        company_class=Segment(company_class, CLASSES.get(company_class, {}).get("label", "Unrecognized class code")),
        registration_number=value[15:21],
    )
