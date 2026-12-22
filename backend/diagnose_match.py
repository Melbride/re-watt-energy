from decimal import Decimal

from sqlalchemy import select

from app.database import get_db
from app.models import BuyerRequirement, Listing
from app.services.units import are_compatible, to_base

# leave as None to check your newest requirement, or put an id like 4
REQUIREMENT_ID = None

db = next(get_db())

# loads the chosen requirement, or the newest one
if REQUIREMENT_ID is None:
    requirement = db.scalar(select(BuyerRequirement).order_by(BuyerRequirement.id.desc()))
else:
    requirement = db.get(BuyerRequirement, REQUIREMENT_ID)
if requirement is None:
    raise SystemExit("Requirement not found")

print("REQUIREMENT", requirement.id, ":", requirement.material_id, requirement.unit,
      requirement.quantity_base, requirement.acceptable_conditions,
      requirement.delivery_counties, requirement.required_by,
      requirement.target_price_per_unit, requirement.currency, requirement.status)

counties = {county.casefold() for county in requirement.delivery_counties}
acceptable = {condition.lower() for condition in requirement.acceptable_conditions}

# checks every listing against the same rules the matcher uses and prints why it fails
for listing in db.scalars(select(Listing)).all():
    problems = []
    if listing.status not in {"active", "partially_allocated"}:
        problems.append(f"status is {listing.status}")
    if listing.quantity_available_base <= 0:
        problems.append("no quantity available")
    if listing.material_id != requirement.material_id:
        problems.append(f"material_id {listing.material_id} is not {requirement.material_id}")
    if not are_compatible(listing.unit, requirement.unit):
        problems.append(f"unit {listing.unit} does not fit {requirement.unit}")
    if acceptable and listing.condition.lower() not in acceptable:
        problems.append(f"condition is {listing.condition!r}")
    if counties and (not listing.county or listing.county.casefold() not in counties):
        problems.append(f"county is {listing.county!r}, wanted one of {sorted(counties)}")
    if (requirement.required_by and listing.available_from
            and listing.available_from > requirement.required_by):
        problems.append("available_from is after required_by")

    # converts the listing's price into the buyer's unit, then compares it to the target
    if requirement.target_price_per_unit is not None and listing.price_per_unit is not None:
        price = Decimal(listing.price_per_unit) * to_base(1, requirement.unit) / to_base(1, listing.unit)
        if listing.currency.upper() != requirement.currency.upper():
            problems.append(f"currency {listing.currency} is not {requirement.currency}")
        elif price > requirement.target_price_per_unit:
            problems.append(f"price {price:.2f} is above the target {requirement.target_price_per_unit}")

    print(listing.id, listing.title, "->", problems or "OK")