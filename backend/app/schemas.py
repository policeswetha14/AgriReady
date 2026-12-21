from pydantic import BaseModel, EmailStr, Field


class AuthRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=8)


class RegisterRequest(AuthRequest):
    full_name: str = Field(min_length=2, max_length=200)


class ProfileUpdate(BaseModel):
    full_name: str | None = None
    state: str | None = None
    district: str | None = None
    village: str | None = None
    date_of_birth: str | None = None
    preferred_language: str | None = None
    farming_category: str | None = None
    landholding_acres: float | None = None
    irrigation: str | None = None
    crops: list[str] | None = None
    consent: bool | None = None


class SchemeCreate(BaseModel):
    name: str
    description: str
    department: str
    category: str
    scope: str = "Central"
    applicable_states: list[str] = []
    eligibility_rules: list[dict] = []
    required_documents: list[str] = []
    application_opening_date: str | None = None
    application_closing_date: str | None = None
    benefits: str | None = None
    official_application_url: str | None = None
    official_source_url: str | None = None
    last_verified_date: str | None = None
    verification_status: str = "Requires verification"
    active: bool = True


class ApplicationUpdate(BaseModel):
    progress_status: str
    reference_number: str | None = None
