from sqlalchemy import create_engine, Column, Integer, String, DateTime, ForeignKey, Boolean, Text
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, relationship
from sqlalchemy.sql import func
import os

DATABASE_URL = "sqlite:///./fantasy_olympics.db"

engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()

class User(Base):
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True, nullable=False)
    password = Column(String, nullable=True)  # Nullable for OAuth users
    name = Column(String, nullable=False)
    role = Column(String, default="user")
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # OAuth fields
    yahoo_id = Column(String, unique=True, nullable=True, index=True)
    profile_picture = Column(String, nullable=True)
    login_method = Column(String, default="local")  # 'local', 'yahoo'
    
    # Relationships
    created_tournaments = relationship("Tournament", back_populates="creator")
    participants = relationship("TournamentParticipant", back_populates="user")
    created_game_rules = relationship("GameRule", back_populates="creator")

class Tournament(Base):
    __tablename__ = "tournaments"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    description = Column(Text)
    status = Column(String, default="setup")
    max_participants = Column(Integer, default=8)
    created_by = Column(Integer, ForeignKey("users.id"))
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    creator = relationship("User", back_populates="created_tournaments")
    participants = relationship("TournamentParticipant", back_populates="tournament")
    matches = relationship("Match", back_populates="tournament")

class TournamentParticipant(Base):
    __tablename__ = "tournament_participants"
    
    id = Column(Integer, primary_key=True, index=True)
    tournament_id = Column(Integer, ForeignKey("tournaments.id"))
    user_id = Column(Integer, ForeignKey("users.id"))
    team_name = Column(String)
    seed = Column(Integer)
    
    # Relationships
    tournament = relationship("Tournament", back_populates="participants")
    user = relationship("User", back_populates="participants")
    participant1_matches = relationship("Match", foreign_keys="Match.participant1_id", back_populates="participant1")
    participant2_matches = relationship("Match", foreign_keys="Match.participant2_id", back_populates="participant2")
    won_matches = relationship("Match", foreign_keys="Match.winner_id", back_populates="winner")

class Match(Base):
    __tablename__ = "matches"
    
    id = Column(Integer, primary_key=True, index=True)
    tournament_id = Column(Integer, ForeignKey("tournaments.id"))
    round = Column(Integer)
    match_number = Column(Integer)
    participant1_id = Column(Integer, ForeignKey("tournament_participants.id"), nullable=True)
    participant2_id = Column(Integer, ForeignKey("tournament_participants.id"), nullable=True)
    winner_id = Column(Integer, ForeignKey("tournament_participants.id"), nullable=True)
    rules = Column(Text)
    status = Column(String, default="scheduled")
    scheduled_time = Column(DateTime(timezone=True))
    completed_time = Column(DateTime(timezone=True))
    
    # Relationships
    tournament = relationship("Tournament", back_populates="matches")
    participant1 = relationship("TournamentParticipant", foreign_keys=[participant1_id], back_populates="participant1_matches")
    participant2 = relationship("TournamentParticipant", foreign_keys=[participant2_id], back_populates="participant2_matches")
    winner = relationship("TournamentParticipant", foreign_keys=[winner_id], back_populates="won_matches")

class GameRule(Base):
    __tablename__ = "game_rules"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    description = Column(Text)
    rules_json = Column(Text)
    created_by = Column(Integer, ForeignKey("users.id"))
    is_template = Column(Boolean, default=True)
    
    # Relationships
    creator = relationship("User", back_populates="created_game_rules")

class MatchScore(Base):
    __tablename__ = "match_scores"
    
    id = Column(Integer, primary_key=True, index=True)
    match_id = Column(Integer, ForeignKey("matches.id"))
    participant_id = Column(Integer, ForeignKey("tournament_participants.id"))
    score = Column(Integer, default=0)
    additional_stats = Column(Text)

# Create tables
Base.metadata.create_all(bind=engine)

# Dependency to get database session
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close() 