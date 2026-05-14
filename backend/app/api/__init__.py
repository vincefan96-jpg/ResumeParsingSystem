from app.api.auth import router as auth_router
from app.api.resume import router as resume_router
from app.api.position import router as position_router
from app.api.match import router as match_router
from app.api.skill import router as skill_router

all_routers = [
    auth_router,
    resume_router,
    position_router,
    match_router,
    skill_router
]
