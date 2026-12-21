from fastapi import Depends, FastAPI, HTTPException, Header
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from app.database import Base, engine, get_db
from app.models import Application, Recommendation, Scheme, SchemeAudit, Session as AuthSession, User
from app.schemas import ApplicationUpdate, AuthRequest, ProfileUpdate, RegisterRequest, SchemeCreate
from app.security import get_current_user, hash_password, require_admin, verify_password
from app.engine import evaluate_profile
from app.seed import seed

Base.metadata.create_all(bind=engine)
seed()

app = FastAPI(title="Agri Scheme Eligibility API", version="1.0.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


def user_profile(user: User) -> dict:
    return {
        "id": user.id, "full_name": user.full_name, "email": user.email, "role": user.role,
        "state": user.state, "district": user.district, "village": user.village,
        "date_of_birth": user.date_of_birth, "preferred_language": user.preferred_language,
        "farming_category": user.farming_category, "landholding_acres": user.landholding_acres,
        "irrigation": user.irrigation, "crops": user.crops or [], "consent": user.consent,
    }


@app.get("/api/health")
def health():
    return {"status": "ok"}


@app.post("/api/auth/register")
def register(payload: RegisterRequest, db: Session = Depends(get_db)):
    if db.query(User).filter(User.email == str(payload.email).lower()).first():
        raise HTTPException(409, "An account already exists with this email")
    user = User(full_name=payload.full_name, email=str(payload.email).lower(),
                password_hash=hash_password(payload.password))
    db.add(user)
    db.flush()
    auth = AuthSession(user_id=user.id)
    db.add(auth)
    db.commit()
    db.refresh(auth)
    return {"token": auth.token, "user": user_profile(user)}


@app.post("/api/auth/login")
def login(payload: AuthRequest, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == str(payload.email).lower()).first()
    if not user or not verify_password(payload.password, user.password_hash):
        raise HTTPException(401, "Invalid email or password")
    auth = AuthSession(user_id=user.id)
    db.add(auth)
    db.commit()
    db.refresh(auth)
    return {"token": auth.token, "user": user_profile(user)}


@app.post("/api/auth/logout")
def logout(authorization: str | None = Header(default=None), db: Session = Depends(get_db)):
    if authorization and authorization.startswith("Bearer "):
        db.query(AuthSession).filter(AuthSession.token == authorization.removeprefix("Bearer ").strip()).delete()
        db.commit()
    return {"status": "logged out"}


@app.get("/api/profile")
def profile(user: User = Depends(get_current_user)):
    return user_profile(user)


@app.put("/api/profile")
def update_profile(payload: ProfileUpdate, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(user, field, value)
    db.commit()
    db.refresh(user)
    return user_profile(user)


@app.get("/api/schemes")
def list_schemes(db: Session = Depends(get_db)):
    return [
        {c.name: getattr(s, c.name) for c in s.__table__.columns}
        for s in db.query(Scheme).filter(Scheme.active == True).all()
    ]


@app.post("/api/recommendations/run")
def run_recommendations(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    profile_data = user_profile(user)
    results = []
    db.query(Recommendation).filter(Recommendation.user_id == user.id).delete()
    for scheme in db.query(Scheme).filter(Scheme.active == True).all():
        if scheme.verification_status.lower() in ("unverified placeholder", "requires verification"):
            pass
        scheme_data = {
            "eligibility_rules": scheme.eligibility_rules,
            "required_documents": scheme.required_documents,
            "official_application_url": scheme.official_application_url,
            "official_source_url": scheme.official_source_url,
            "application_closing_date": scheme.application_closing_date,
            "verification_status": scheme.verification_status,
        }
        evaluation = evaluate_profile(profile_data, scheme_data)
        db.add(Recommendation(user_id=user.id, scheme_id=scheme.id,
                              status=evaluation["status"], evaluation=evaluation))
        results.append({"scheme": {c.name: getattr(scheme, c.name) for c in scheme.__table__.columns},
                        "evaluation": evaluation})
    db.commit()
    return results


@app.get("/api/recommendations/history")
def recommendation_history(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    return [
        {"id": r.id, "scheme_id": r.scheme_id, "status": r.status,
         "evaluation": r.evaluation, "created_at": r.created_at.isoformat()}
        for r in db.query(Recommendation).filter(Recommendation.user_id == user.id).order_by(Recommendation.created_at.desc()).all()
    ]


@app.get("/api/applications")
def applications(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    rows = db.query(Application).filter(Application.user_id == user.id).all()
    return [
        {"id": r.id, "scheme_id": r.scheme_id,
         "scheme_name": db.get(Scheme, r.scheme_id).name,
         "progress_status": r.progress_status, "reference_number": r.reference_number}
        for r in rows
    ]


@app.put("/api/applications/{scheme_id}")
def save_application(scheme_id: int, payload: ApplicationUpdate, db: Session = Depends(get_db),
                     user: User = Depends(get_current_user)):
    if not db.get(Scheme, scheme_id):
        raise HTTPException(404, "Scheme not found")
    row = db.query(Application).filter(Application.user_id == user.id,
                                        Application.scheme_id == scheme_id).first()
    if not row:
        row = Application(user_id=user.id, scheme_id=scheme_id)
        db.add(row)
    row.progress_status = payload.progress_status
    row.reference_number = payload.reference_number
    db.commit()
    db.refresh(row)
    return {"id": row.id, "scheme_id": row.scheme_id, "progress_status": row.progress_status,
            "reference_number": row.reference_number}


@app.post("/api/admin/schemes")
def create_scheme(payload: SchemeCreate, db: Session = Depends(get_db),
                  admin: User = Depends(require_admin)):
    scheme = Scheme(**payload.model_dump())
    db.add(scheme)
    db.flush()
    db.add(SchemeAudit(scheme_id=scheme.id, admin_id=admin.id, action="create",
                       snapshot=payload.model_dump()))
    db.commit()
    db.refresh(scheme)
    return {c.name: getattr(scheme, c.name) for c in scheme.__table__.columns}
