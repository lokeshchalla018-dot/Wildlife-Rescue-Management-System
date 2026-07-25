"""
seed_data.py
------------
Populates the database with:
  1. A demo administrator account (credentials from config/.env)
  2. A set of realistic sample rescue requests covering every status
     and priority level, so the dashboard/charts/search look meaningful
     immediately after setup.

Run with:
    flask seed-db

Safe to run multiple times: it checks for existing data before inserting.
"""

from datetime import datetime, timedelta

from extensions import db
from models import Admin, RescueRequest


def run_seed(app):
    """Create tables (if needed) and insert demo data."""
    db.create_all()

    _seed_admin(app)
    _seed_rescue_requests()

    db.session.commit()


def _seed_admin(app):
    """Create the demo admin account if one doesn't already exist."""
    username = app.config["ADMIN_USERNAME"]
    password = app.config["ADMIN_PASSWORD"]

    existing_admin = Admin.query.filter_by(username=username).first()
    if existing_admin:
        print(f"Admin '{username}' already exists - skipping.")
        return

    admin = Admin(username=username, full_name="Chief Wildlife Rescue Officer")
    admin.set_password(password)
    db.session.add(admin)
    print(f"Created demo admin account: username='{username}', password='{password}'")


def _seed_rescue_requests():
    """Insert a handful of realistic sample rescue requests, if the table is empty."""
    if RescueRequest.query.count() > 0:
        print("Rescue requests already exist - skipping sample data.")
        return

    now = datetime.utcnow()

    sample_requests = [
        dict(
            animal_name="Spotted Deer (Fawn)",
            species="Axis axis",
            condition="Orphaned",
            priority="High",
            location="Near Ganga Bridge, Sector 12",
            district="Visakhapatnam",
            latitude=17.6868,
            longitude=83.2185,
            reporter_name="Ramesh Kumar",
            phone_number="9876543210",
            description=(
                "Found a young spotted deer fawn alone near the riverbank for over two hours "
                "with no mother in sight. It appears weak and is not moving much."
            ),
            status="Pending",
            days_ago=0,
        ),
        dict(
            animal_name="Indian Peacock",
            species="Pavo cristatus",
            condition="Injured",
            priority="Medium",
            location="Behind Community Hall, Green Park",
            district="Vijayawada",
            latitude=16.5062,
            longitude=80.6480,
            reporter_name="Lakshmi Devi",
            phone_number="9123456780",
            description=(
                "A peacock was hit by a passing vehicle and is limping badly with a visibly "
                "injured left leg. It is currently sheltering under a parked auto-rickshaw."
            ),
            status="Assigned",
            days_ago=1,
        ),
        dict(
            animal_name="Leopard Cub",
            species="Panthera pardus fusca",
            condition="Trapped",
            priority="Critical",
            location="Old Well, Konda Village Outskirts",
            district="Anantapur",
            latitude=14.6819,
            longitude=77.6006,
            reporter_name="Suresh Reddy",
            phone_number="9988776655",
            description=(
                "A leopard cub has fallen into an abandoned open well and is crying "
                "continuously. Villagers have gathered and are keeping their distance, but "
                "the mother leopard may be nearby and this needs immediate expert handling."
            ),
            status="Rescue Team Dispatched",
            days_ago=0,
        ),
        dict(
            animal_name="Olive Ridley Turtle",
            species="Lepidochelys olivacea",
            condition="Injured",
            priority="High",
            location="Ramakrishna Beach, Near Lighthouse",
            district="Visakhapatnam",
            latitude=17.7159,
            longitude=83.3374,
            reporter_name="Anitha Rao",
            phone_number="9012345678",
            description=(
                "An adult Olive Ridley turtle washed ashore with what appears to be a deep "
                "propeller cut on its shell. It is still alive but not moving back toward "
                "the water on its own."
            ),
            status="Animal Rescued",
            days_ago=3,
        ),
        dict(
            animal_name="Indian Flying Fox",
            species="Pteropus giganteus",
            condition="Trapped",
            priority="Low",
            location="Under Banyan Tree, Temple Street",
            district="Guntur",
            latitude=16.3067,
            longitude=80.4365,
            reporter_name="Venkat Rao",
            phone_number="9345612780",
            description=(
                "A fruit bat has become entangled in loose kite string hanging from a "
                "banyan tree. It is flapping occasionally but cannot free itself."
            ),
            status="Closed",
            days_ago=5,
        ),
        dict(
            animal_name="Sloth Bear",
            species="Melursus ursinus",
            condition="Endangered Species Sighting",
            priority="Critical",
            location="Fringe of Reserve Forest, Kondapalli Road",
            district="Krishna",
            latitude=16.6134,
            longitude=80.5560,
            reporter_name="Farmers' Collective (via Mahesh)",
            phone_number="9876123450",
            description=(
                "A sloth bear with a cub has been sighted repeatedly near farmland on the "
                "edge of the reserve forest, raising concern for both the animals' safety "
                "and nearby residents. Needs officer assessment before it becomes a conflict."
            ),
            status="Pending",
            days_ago=0,
        ),
        dict(
            animal_name="Barn Owl",
            species="Tyto alba",
            condition="Sick",
            priority="Medium",
            location="School Compound, Ward 7",
            district="Nellore",
            latitude=14.4426,
            longitude=79.9865,
            reporter_name="Priya Sharma",
            phone_number="9765432109",
            description=(
                "A barn owl has been sitting motionless on the ground in the school "
                "compound since morning. It does not fly away even when approached "
                "closely, which is unusual and concerning."
            ),
            status="Assigned",
            days_ago=2,
        ),
        dict(
            animal_name="Indian Star Tortoise",
            species="Geochelone elegans",
            condition="Other",
            priority="Low",
            location="Roadside near Bus Stand",
            district="Kurnool",
            latitude=15.8281,
            longitude=78.0373,
            reporter_name="Mohammed Ali",
            phone_number="9012398765",
            description=(
                "A star tortoise, likely an escaped or abandoned pet given the species is "
                "protected, was found wandering near a busy roadside bus stand. It appears "
                "unharmed but is at serious risk from traffic."
            ),
            status="Animal Rescued",
            days_ago=6,
        ),
        dict(
            animal_name="Rhesus Macaque",
            species="Macaca mulatta",
            condition="Injured",
            priority="Medium",
            location="Rooftop, Market Street",
            district="Guntur",
            latitude=16.3016,
            longitude=80.4423,
            reporter_name="Kavitha Reddy",
            phone_number="9345098712",
            description=(
                "A monkey appears to have an injured arm, possibly from an electric wire "
                "shock, and has not moved from the same rooftop for a full day."
            ),
            status="Pending",
            days_ago=0,
        ),
    ]

    for data in sample_requests:
        days_ago = data.pop("days_ago")
        created = now - timedelta(days=days_ago, hours=data.get("_hour_offset", 0))
        rescue_request = RescueRequest(**data, created_date=created, updated_date=created)
        db.session.add(rescue_request)

    print(f"Inserted {len(sample_requests)} sample rescue requests.")
