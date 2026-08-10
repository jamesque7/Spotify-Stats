"""Database setup + models for the Spotify Stats app.

For now everything database-related lives in this one file so it's easy to learn
in one place. In a bigger app you'd usually split the "plumbing" (engine/session)
into a separate database.py and keep only the table models here — a tidy-up for
later, once the concepts click.
"""
from sqlalchemy import create_engine, Column, Integer, String
from sqlalchemy.orm import declarative_base, sessionmaker


# --- 1. The ENGINE: our connection to the actual database -------------------
# SQLite keeps the whole database in a single file (spotify_stats.db). The
# check_same_thread=False bit is a SQLite-specific requirement: FastAPI may touch
# the database from different threads, and without this SQLite would refuse.
engine = create_engine(
    "sqlite:///spotify_stats.db",
    connect_args={"check_same_thread": False},
)

# --- 2. The SESSION factory: how we open a "workspace" to read/write --------
# Later we'll call SessionLocal() whenever we need to talk to the database,
# do our adds/queries, then commit and close.
SessionLocal = sessionmaker(bind=engine)

# --- 3. The BASE: the parent class every table model inherits from ----------
# SQLAlchemy uses it to keep a registry of all our models so it can build tables.
Base = declarative_base()


# --- 4. The Play MODEL: one row = one track you listened to -----------------
class Play(Base):
    __tablename__ = "plays"  # the table will be called "plays"

    # A model attribute = a table COLUMN. Each column needs a type. Here's the
    # worked example — an auto-incrementing unique id for every row:
    id = Column(Integer, primary_key=True)
    played_at = Column(String, unique=True, nullable=False)
    track_name = Column(String)
    artist_name = Column(String)
    durationMS = Column(Integer)


# --- 5. CREATE THE TABLES ---------------------------------------------------
# This looks at every model that inherits from Base and creates any table that
# doesn't exist yet in the .db file. It's safe to run on every startup because
# it silently skips tables that already exist.
#
Base.metadata.create_all(bind=engine)