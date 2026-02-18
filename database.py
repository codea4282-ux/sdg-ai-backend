from sqlalchemy import Column, Integer, String, create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker

DATABASE_URL = "sqlite:///./sdg_leaderboard.db"

engine = create_engine(
    DATABASE_URL, connect_args={"check_same_thread": False}
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()


# -----------------------------
# USER TABLE
# -----------------------------
class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, unique=True, index=True)
    country = Column(String)
    total_points = Column(Integer, default=0)


# -----------------------------
# USED IMAGES TABLE (Anti-Cheat)
# -----------------------------
class UsedImage(Base):
    __tablename__ = "used_images"

    id = Column(Integer, primary_key=True, index=True)
    image_hash = Column(String, unique=True, index=True)


# -----------------------------
# GLOBAL IMPACT STATS TABLE
# -----------------------------
class ImpactStats(Base):
    __tablename__ = "impact_stats"

    id = Column(Integer, primary_key=True, index=True)
    plastic_collected = Column(Integer, default=0)
    trees_planted = Column(Integer, default=0)
    emissions_reduced = Column(Integer, default=0)
    total_points_awarded = Column(Integer, default=0)


# Create tables automatically
Base.metadata.create_all(bind=engine)
