from pydantic import BaseModel, EmailStr
from typing import Optional, List, Any
from datetime import datetime

# Auth models
class UserLogin(BaseModel):
    email: EmailStr
    password: str

class UserRegister(BaseModel):
    email: EmailStr
    password: str
    name: str

class UserResponse(BaseModel):
    id: int
    email: str
    name: str
    role: str
    created_at: Optional[datetime] = None
    yahoo_id: Optional[str] = None
    profile_picture: Optional[str] = None
    login_method: str = "local"

    class Config:
        from_attributes = True

class LoginResponse(BaseModel):
    token: str
    user: UserResponse

# OAuth models
class OAuthStartResponse(BaseModel):
    authorization_url: str
    state: str

class OAuthCallbackRequest(BaseModel):
    code: str
    state: str

# Tournament models
class TournamentCreate(BaseModel):
    name: str
    description: Optional[str] = None
    maxParticipants: int = 8

class TournamentResponse(BaseModel):
    id: int
    name: str
    description: Optional[str] = None
    status: str
    max_participants: int
    created_by: int
    created_at: datetime
    created_by_name: Optional[str] = None

    class Config:
        from_attributes = True

class ParticipantCreate(BaseModel):
    teamName: str

class ParticipantResponse(BaseModel):
    id: int
    tournament_id: int
    user_id: int
    team_name: str
    seed: int
    user_name: Optional[str] = None

    class Config:
        from_attributes = True

class MatchResponse(BaseModel):
    id: int
    tournament_id: int
    round: int
    match_number: int
    participant1_id: Optional[int] = None
    participant2_id: Optional[int] = None
    winner_id: Optional[int] = None
    rules: Optional[str] = None
    status: str
    scheduled_time: Optional[datetime] = None
    completed_time: Optional[datetime] = None
    participant1_name: Optional[str] = None
    participant2_name: Optional[str] = None
    winner_name: Optional[str] = None

    class Config:
        from_attributes = True

class TournamentDetailResponse(TournamentResponse):
    participants: List[ParticipantResponse] = []
    matches: List[MatchResponse] = []

class MatchWinnerUpdate(BaseModel):
    winnerId: int

# Game rules models
class GameRuleCreate(BaseModel):
    name: str
    description: Optional[str] = None
    rules: Any

class GameRuleResponse(BaseModel):
    id: int
    name: str
    description: Optional[str] = None
    rules_json: Optional[str] = None
    created_by: int
    is_template: bool

    class Config:
        from_attributes = True

# Error response
class ErrorResponse(BaseModel):
    error: str 