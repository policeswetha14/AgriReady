from app.database import SessionLocal
from app.models import User, Scheme
from app.security import hash_password


def seed():
    db = SessionLocal()
    if not db.query(User).filter(User.email == "admin@agriready.local").first():
        db.add(User(full_name="Platform Administrator", email="admin@agriready.local",
                    password_hash=hash_password("Admin@12345"), role="admin"))
    if db.query(Scheme).count() == 0:
        db.add(Scheme(
            name="PM-KISAN (Demonstration Entry)",
            description="A clearly labelled demo entry for architecture testing. Verify all details through official sources before use.",
            department="Department of Agriculture and Farmers Welfare",
            category="Financial assistance",
            scope="Central",
            applicable_states=["All states"],
            eligibility_rules=[
                {"field": "landholding_acres", "operator": "lte", "value": 10, "label": "Landholding is within the illustrative limit", "required": True},
                {"field": "farming_category", "operator": "in", "value": ["Small farmer", "Marginal farmer", "Other"], "label": "Farmer category is provided", "required": True},
            ],
            required_documents=["Farmer registration details", "Land-related records", "Bank account details"],
            benefits="Illustrative benefit amount: verify against the official PM-KISAN portal.",
            official_application_url="https://pmkisan.gov.in/",
            official_source_url="https://pmkisan.gov.in/",
            last_verified_date="2026-12-21",
            verification_status="Requires independent verification",
            active=True,
        ))
        db.add(Scheme(
            name="State Irrigation Support (Placeholder)",
            description="Placeholder scheme entry for state and irrigation matching. It is not an official programme record.",
            department="State Agriculture Department",
            category="Irrigation",
            scope="State",
            applicable_states=["Tamil Nadu", "Karnataka", "Kerala", "Andhra Pradesh", "Telangana"],
            eligibility_rules=[
                {"field": "state", "operator": "in", "value": ["Tamil Nadu", "Karnataka", "Kerala", "Andhra Pradesh", "Telangana"], "label": "State is in the illustrative coverage area", "required": True},
                {"field": "irrigation", "operator": "in", "value": ["Rain-fed", "Canal", "Well", "Drip", "Sprinkler"], "label": "Irrigation information is provided", "required": True},
            ],
            required_documents=["Identity proof", "Land-related records"],
            verification_status="Unverified placeholder",
            active=True,
        ))
    db.commit()
    db.close()
