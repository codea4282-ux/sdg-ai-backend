from fastapi import FastAPI, File, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import func
from scanner import scan_image
from task_verifier import verify_task
from eco_chat import eco_chat
from database import SessionLocal, User, UsedImage, ImpactStats

app = FastAPI()

# -----------------------------
# CORS (REQUIRED FOR WEBSITE)
# -----------------------------
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Change to your domain later if needed
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# -----------------------------
# HOME
# -----------------------------
@app.get("/")
def home():
    return {"message": "SDG AI Backend Running"}

# -----------------------------
# VERIFY TASK (WITH IMPACT TRACKING)
# -----------------------------
@app.post("/verify-task")
async def verify(username: str, country: str, task_type: str, file: UploadFile = File(...)):

    image_bytes = await file.read()
    scan_result = scan_image(image_bytes)

    db = SessionLocal()

    # Anti-cheat check (duplicate image hash)
    existing_hash = db.query(UsedImage).filter_by(
        image_hash=scan_result["image_hash"]
    ).first()

    if existing_hash:
        db.close()
        return {
            "status": "error",
            "message": "Image already used",
            "task_completed": False,
            "points_awarded": 0
        }

    verification = verify_task(task_type, scan_result["detected_objects"])

    if verification["task_completed"]:

        # Save image hash
        db.add(UsedImage(image_hash=scan_result["image_hash"]))

        # Get or create user
        user = db.query(User).filter_by(username=username).first()

        if not user:
            user = User(username=username, country=country, total_points=0)
            db.add(user)

        user.total_points += verification["points_awarded"]

        # GLOBAL IMPACT UPDATE
        impact = db.query(ImpactStats).first()

        if not impact:
            impact = ImpactStats()
            db.add(impact)

        if task_type == "collect_plastic":
            impact.plastic_collected += 1

        elif task_type == "plant_tree":
            impact.trees_planted += 1

        elif task_type == "reduce_emissions":
            impact.emissions_reduced += 1

        impact.total_points_awarded += verification["points_awarded"]

        db.commit()

    db.close()

    return {
        "status": "success",
        **scan_result,
        **verification
    }

# -----------------------------
# INDIVIDUAL LEADERBOARD
# -----------------------------
@app.get("/leaderboard")
def leaderboard():

    db = SessionLocal()
    users = db.query(User).order_by(User.total_points.desc()).all()
    db.close()

    ranked_list = []

    for index, user in enumerate(users, start=1):
        ranked_list.append({
            "rank": index,
            "username": user.username,
            "country": user.country,
            "total_points": user.total_points
        })

    return ranked_list

# -----------------------------
# COUNTRY LEADERBOARD
# -----------------------------
@app.get("/country-leaderboard")
def country_leaderboard():

    db = SessionLocal()

    results = (
        db.query(User.country, func.sum(User.total_points).label("total_points"))
        .group_by(User.country)
        .order_by(func.sum(User.total_points).desc())
        .all()
    )

    db.close()

    ranked_countries = []

    for index, (country, total_points) in enumerate(results, start=1):
        ranked_countries.append({
            "rank": index,
            "country": country,
            "total_points": total_points
        })

    return ranked_countries

# -----------------------------
# GLOBAL IMPACT
# -----------------------------
@app.get("/global-impact")
def global_impact():

    db = SessionLocal()
    impact = db.query(ImpactStats).first()
    db.close()

    if not impact:
        return {
            "plastic_collected": 0,
            "trees_planted": 0,
            "emissions_reduced": 0,
            "total_points_awarded": 0
        }

    return {
        "plastic_collected": impact.plastic_collected,
        "trees_planted": impact.trees_planted,
        "emissions_reduced": impact.emissions_reduced,
        "total_points_awarded": impact.total_points_awarded
    }

# -----------------------------
# IMAGE SCAN ONLY
# -----------------------------
@app.post("/scan")
async def scan(file: UploadFile = File(...)):
    image_bytes = await file.read()
    return scan_image(image_bytes)

# -----------------------------
# CHATBOT
# -----------------------------
@app.post("/chat")
async def chat(message: str):
    return eco_chat(message)
