from sqlalchemy import create_engine, Column, Integer, String
from sqlalchemy.orm import declarative_base, sessionmaker

engine = create_engine(
    "sqlite:///spotify_stats.db",
    connect_args={"check_same_thread": False},
)

SessionLocal = sessionmaker(bind=engine)
Base = declarative_base()


class Play(Base):
    __tablename__ = "plays" 

    id = Column(Integer, primary_key=True)
    playedAt = Column(String, unique=True, nullable=False)
    trackName = Column(String)
    artistName = Column(String)
    durationMS = Column(Integer)

Base.metadata.create_all(bind=engine)