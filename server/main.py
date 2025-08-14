from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import RedirectResponse
from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import List
import json
import math
from contextlib import asynccontextmanager

from database import get_db, User, Tournament, TournamentParticipant, Match, GameRule
from models import (
    UserLogin, UserRegister, LoginResponse, UserResponse,
    TournamentCreate, TournamentResponse, TournamentDetailResponse,
    ParticipantCreate, ParticipantResponse, MatchResponse,
    MatchWinnerUpdate, GameRuleCreate, GameRuleResponse,
    ErrorResponse, OAuthStartResponse, OAuthCallbackRequest
)
from auth import (
    verify_password, get_password_hash, create_access_token,
    get_current_user, require_admin
)
from oauth import yahoo_oauth
from config import settings, validate_oauth_config

def advance_winner_to_next_round(db: Session, completed_match: Match):
    """
    Advance the winner of a completed match to the next round.
    """
    if not completed_match.winner_id:
        return
    
    tournament_id = completed_match.tournament_id
    current_round = completed_match.round
    current_match_number = completed_match.match_number
    
    # Calculate which match in the next round this winner should advance to
    next_round = current_round + 1
    next_match_number = math.ceil(current_match_number / 2)
    
    # Find the next round match
    next_match = db.query(Match).filter(
        Match.tournament_id == tournament_id,
        Match.round == next_round,
        Match.match_number == next_match_number
    ).first()
    
    if next_match:
        # Determine if this winner goes to participant1 or participant2 slot
        # Odd-numbered matches in current round go to participant1, even go to participant2
        if current_match_number % 2 == 1:
            # Odd match number -> participant1 slot
            next_match.participant1_id = completed_match.winner_id
        else:
            # Even match number -> participant2 slot
            next_match.participant2_id = completed_match.winner_id
        
        db.commit()

# Initialize default admin user
async def create_default_admin():
    db = next(get_db())
    try:
        existing_admin = db.query(User).filter(User.email == "svidron.robert@gmail.com").first()
        
        if not existing_admin:
            hashed_password = get_password_hash("Plexpass")
            admin_user = User(
                email="svidron.robert@gmail.com",
                password=hashed_password,
                name="Robert Svidron",
                role="admin",
                login_method="local"
            )
            db.add(admin_user)
            db.commit()
            print("Default admin user created")
    finally:
        db.close()

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    await create_default_admin()
    validate_oauth_config()
    yield
    # Shutdown
    pass

app = FastAPI(title="Fantasy Olympics API", version="1.0.0", lifespan=lifespan)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Auth routes
@app.post("/api/auth/login", response_model=LoginResponse)
async def login(user_login: UserLogin, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == user_login.email).first()
    
    if not user or not user.password or not verify_password(user_login.password, user.password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid credentials"
        )
    
    token = create_access_token(
        data={"id": user.id, "email": user.email, "role": user.role}
    )
    
    return LoginResponse(
        token=token,
        user=UserResponse(
            id=user.id,
            email=user.email,
            name=user.name,
            role=user.role,
            yahoo_id=user.yahoo_id,
            profile_picture=user.profile_picture,
            login_method=user.login_method
        )
    )

@app.post("/api/auth/register", response_model=LoginResponse)
async def register(user_register: UserRegister, db: Session = Depends(get_db)):
    existing_user = db.query(User).filter(User.email == user_register.email).first()
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="User already exists"
        )
    
    hashed_password = get_password_hash(user_register.password)
    user = User(
        email=user_register.email,
        password=hashed_password,
        name=user_register.name,
        role="user",
        login_method="local"
    )
    
    db.add(user)
    db.commit()
    db.refresh(user)
    
    token = create_access_token(
        data={"id": user.id, "email": user.email, "role": user.role}
    )
    
    return LoginResponse(
        token=token,
        user=UserResponse(
            id=user.id,
            email=user.email,
            name=user.name,
            role=user.role,
            login_method=user.login_method
        )
    )

# Yahoo OAuth routes
@app.get("/api/auth/yahoo/start", response_model=OAuthStartResponse)
async def start_yahoo_oauth():
    """Start Yahoo OAuth flow"""
    if not settings.YAHOO_CLIENT_ID or not settings.YAHOO_CLIENT_SECRET:
        raise HTTPException(
            status_code=500,
            detail="Yahoo OAuth not configured"
        )
    
    state = yahoo_oauth.generate_state()
    authorization_url = yahoo_oauth.get_authorization_url(state)
    
    return OAuthStartResponse(
        authorization_url=authorization_url,
        state=state
    )

@app.get("/api/auth/yahoo/callback")
async def yahoo_oauth_callback(
    code: str,
    state: str,
    db: Session = Depends(get_db)
):
    """Handle Yahoo OAuth callback"""
    try:
        # Exchange code for token
        token_data = await yahoo_oauth.exchange_code_for_token(code)
        access_token = token_data.get("access_token")
        
        if not access_token:
            raise HTTPException(status_code=400, detail="No access token received")
        
        # Get user info from Yahoo
        user_info = await yahoo_oauth.get_user_info(access_token)
        
        yahoo_id = user_info.get("sub")
        email = user_info.get("email")
        name = user_info.get("name", user_info.get("given_name", "Yahoo User"))
        profile_picture = user_info.get("picture")
        
        if not yahoo_id or not email:
            raise HTTPException(status_code=400, detail="Incomplete user information from Yahoo")
        
        # Check if user exists by Yahoo ID
        user = db.query(User).filter(User.yahoo_id == yahoo_id).first()
        
        if not user:
            # Check if user exists by email
            user = db.query(User).filter(User.email == email).first()
            if user:
                # Link existing account to Yahoo
                user.yahoo_id = yahoo_id
                user.profile_picture = profile_picture
                user.login_method = "yahoo"
            else:
                # Create new user
                user = User(
                    email=email,
                    name=name,
                    role="user",
                    yahoo_id=yahoo_id,
                    profile_picture=profile_picture,
                    login_method="yahoo"
                )
                db.add(user)
        
        db.commit()
        db.refresh(user)
        
        # Create JWT token
        jwt_token = create_access_token(
            data={"id": user.id, "email": user.email, "role": user.role}
        )
        
        # Redirect to frontend with token
        frontend_url = f"{settings.FRONTEND_URL}/auth/callback?token={jwt_token}"
        return RedirectResponse(url=frontend_url)
        
    except Exception as e:
        error_url = f"{settings.FRONTEND_URL}/auth/error?message={str(e)}"
        return RedirectResponse(url=error_url)

# User routes
@app.get("/api/users", response_model=List[UserResponse])
async def get_all_users(
    current_user: User = Depends(require_admin),
    db: Session = Depends(get_db)
):
    users = db.query(User).order_by(User.created_at.desc()).all()
    return users

@app.get("/api/users/me", response_model=UserResponse)
async def get_current_user_info(current_user: User = Depends(get_current_user)):
    return current_user

# Tournament routes
@app.get("/api/tournaments", response_model=List[TournamentResponse])
async def get_tournaments(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    tournaments = db.query(Tournament, User.name.label("created_by_name"))\
        .join(User, Tournament.created_by == User.id)\
        .order_by(Tournament.created_at.desc()).all()
    
    result = []
    for tournament, created_by_name in tournaments:
        tournament_dict = {
            "id": tournament.id,
            "name": tournament.name,
            "description": tournament.description,
            "status": tournament.status,
            "max_participants": tournament.max_participants,
            "created_by": tournament.created_by,
            "created_at": tournament.created_at,
            "created_by_name": created_by_name
        }
        result.append(TournamentResponse(**tournament_dict))
    
    return result

@app.post("/api/tournaments", response_model=TournamentResponse)
async def create_tournament(
    tournament_data: TournamentCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    tournament = Tournament(
        name=tournament_data.name,
        description=tournament_data.description,
        max_participants=tournament_data.maxParticipants,
        created_by=current_user.id
    )
    
    db.add(tournament)
    db.commit()
    db.refresh(tournament)
    
    # Get tournament with creator name
    tournament_with_creator = db.query(Tournament, User.name.label("created_by_name"))\
        .join(User, Tournament.created_by == User.id)\
        .filter(Tournament.id == tournament.id).first()
    
    tournament_obj, created_by_name = tournament_with_creator
    
    return TournamentResponse(
        id=tournament_obj.id,
        name=tournament_obj.name,
        description=tournament_obj.description,
        status=tournament_obj.status,
        max_participants=tournament_obj.max_participants,
        created_by=tournament_obj.created_by,
        created_at=tournament_obj.created_at,
        created_by_name=created_by_name
    )

@app.get("/api/tournaments/{tournament_id}", response_model=TournamentDetailResponse)
async def get_tournament_detail(
    tournament_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    # Get tournament with creator name
    tournament_query = db.query(Tournament, User.name.label("created_by_name"))\
        .join(User, Tournament.created_by == User.id)\
        .filter(Tournament.id == tournament_id).first()
    
    if not tournament_query:
        raise HTTPException(status_code=404, detail="Tournament not found")
    
    tournament, created_by_name = tournament_query
    
    # Get participants
    participants = db.query(TournamentParticipant, User.name.label("user_name"))\
        .join(User, TournamentParticipant.user_id == User.id)\
        .filter(TournamentParticipant.tournament_id == tournament_id)\
        .order_by(TournamentParticipant.seed).all()
    
    participant_list = []
    for participant, user_name in participants:
        participant_list.append(ParticipantResponse(
            id=participant.id,
            tournament_id=participant.tournament_id,
            user_id=participant.user_id,
            team_name=participant.team_name,
            seed=participant.seed,
            user_name=user_name
        ))
    
    # Get matches and then lookup names separately
    matches = db.query(Match).filter(Match.tournament_id == tournament_id)\
        .order_by(Match.round, Match.match_number).all()
    
    match_list = []
    for match in matches:
        participant1_name = None
        participant2_name = None
        winner_name = None
        
        if match.participant1_id:
            p1 = db.query(TournamentParticipant).filter(TournamentParticipant.id == match.participant1_id).first()
            participant1_name = p1.team_name if p1 else None
            
        if match.participant2_id:
            p2 = db.query(TournamentParticipant).filter(TournamentParticipant.id == match.participant2_id).first()
            participant2_name = p2.team_name if p2 else None
            
        if match.winner_id:
            pw = db.query(TournamentParticipant).filter(TournamentParticipant.id == match.winner_id).first()
            winner_name = pw.team_name if pw else None
        
        match_list.append(MatchResponse(
            id=match.id,
            tournament_id=match.tournament_id,
            round=match.round,
            match_number=match.match_number,
            participant1_id=match.participant1_id,
            participant2_id=match.participant2_id,
            winner_id=match.winner_id,
            rules=match.rules,
            status=match.status,
            scheduled_time=match.scheduled_time,
            completed_time=match.completed_time,
            participant1_name=participant1_name,
            participant2_name=participant2_name,
            winner_name=winner_name
        ))
    
    return TournamentDetailResponse(
        id=tournament.id,
        name=tournament.name,
        description=tournament.description,
        status=tournament.status,
        max_participants=tournament.max_participants,
        created_by=tournament.created_by,
        created_at=tournament.created_at,
        created_by_name=created_by_name,
        participants=participant_list,
        matches=match_list
    )

@app.post("/api/tournaments/{tournament_id}/participants", response_model=dict)
async def add_participant(
    tournament_id: int,
    participant_data: ParticipantCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    # Get current participants to determine seed
    participants = db.query(TournamentParticipant)\
        .filter(TournamentParticipant.tournament_id == tournament_id).all()
    seed = len(participants) + 1
    
    participant = TournamentParticipant(
        tournament_id=tournament_id,
        user_id=current_user.id,
        team_name=participant_data.teamName,
        seed=seed
    )
    
    db.add(participant)
    db.commit()
    db.refresh(participant)
    
    return {
        "id": participant.id,
        "team_name": participant.team_name,
        "seed": participant.seed
    }

@app.post("/api/tournaments/{tournament_id}/generate-bracket", response_model=List[MatchResponse])
async def generate_bracket(
    tournament_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    participants = db.query(TournamentParticipant)\
        .filter(TournamentParticipant.tournament_id == tournament_id)\
        .order_by(TournamentParticipant.seed).all()
    
    # Generate bracket matches
    rounds = math.ceil(math.log2(len(participants)))
    match_number = 1
    
    # First round matches
    for i in range(0, len(participants), 2):
        if i + 1 < len(participants):
            match = Match(
                tournament_id=tournament_id,
                round=1,
                match_number=match_number,
                participant1_id=participants[i].id,
                participant2_id=participants[i + 1].id,
                rules="Standard Beer Olympics Rules"
            )
            db.add(match)
            match_number += 1
    
    # Generate subsequent rounds (placeholder matches)
    for round_num in range(2, rounds + 1):
        matches_in_round = 2 ** (rounds - round_num)
        for i in range(matches_in_round):
            match = Match(
                tournament_id=tournament_id,
                round=round_num,
                match_number=i + 1,
                participant1_id=None,
                participant2_id=None,
                rules="Standard Beer Olympics Rules"
            )
            db.add(match)
    
    db.commit()
    
    # Return all matches for the tournament
    matches = db.query(Match).filter(Match.tournament_id == tournament_id)\
        .order_by(Match.round, Match.match_number).all()
    
    match_list = []
    for match in matches:
        participant1_name = None
        participant2_name = None
        winner_name = None
        
        if match.participant1_id:
            p1 = db.query(TournamentParticipant).filter(TournamentParticipant.id == match.participant1_id).first()
            participant1_name = p1.team_name if p1 else None
            
        if match.participant2_id:
            p2 = db.query(TournamentParticipant).filter(TournamentParticipant.id == match.participant2_id).first()
            participant2_name = p2.team_name if p2 else None
            
        if match.winner_id:
            pw = db.query(TournamentParticipant).filter(TournamentParticipant.id == match.winner_id).first()
            winner_name = pw.team_name if pw else None
        
        match_list.append(MatchResponse(
            id=match.id,
            tournament_id=match.tournament_id,
            round=match.round,
            match_number=match.match_number,
            participant1_id=match.participant1_id,
            participant2_id=match.participant2_id,
            winner_id=match.winner_id,
            rules=match.rules,
            status=match.status,
            scheduled_time=match.scheduled_time,
            completed_time=match.completed_time,
            participant1_name=participant1_name,
            participant2_name=participant2_name,
            winner_name=winner_name
        ))
    
    return match_list

@app.put("/api/matches/{match_id}/winner")
async def update_match_winner(
    match_id: int,
    winner_data: MatchWinnerUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    match = db.query(Match).filter(Match.id == match_id).first()
    if not match:
        raise HTTPException(status_code=404, detail="Match not found")
    
    # Validate that the winner is one of the participants
    if winner_data.winnerId not in [match.participant1_id, match.participant2_id]:
        raise HTTPException(status_code=400, detail="Winner must be one of the match participants")
    
    match.winner_id = winner_data.winnerId
    match.status = "completed"
    match.completed_time = func.now()
    
    db.commit()
    
    # Advance winner to next round
    advance_winner_to_next_round(db, match)
    
    return {"success": True}

# Game rules routes
@app.get("/api/game-rules", response_model=List[GameRuleResponse])
async def get_game_rules(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    rules = db.query(GameRule).filter(GameRule.is_template == True)\
        .order_by(GameRule.name).all()
    return rules

@app.post("/api/game-rules")
async def create_game_rule(
    rule_data: GameRuleCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    rule = GameRule(
        name=rule_data.name,
        description=rule_data.description,
        rules_json=json.dumps(rule_data.rules),
        created_by=current_user.id
    )
    
    db.add(rule)
    db.commit()
    db.refresh(rule)
    
    return {"id": rule.id}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=3001) 