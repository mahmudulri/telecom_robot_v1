from fastapi import FastAPI
from app.core.database import init_db

from app.api.routes.recharge import router as recharge_router
from app.api.routes.users import router as users_router
from app.api.routes.history import router as history_router
from app.api.routes.stats import router as stats_router
from app.api.routes.operators import router as operators_router
from app.api.routes.admin import router as admin_router


# 🔥 custom docs URL
app = FastAPI(
    docs_url="/hasanapi/docs",   # 👈 main change
    redoc_url=None               # optional
)


# 🚀 ROUTES
app.include_router(history_router)
app.include_router(stats_router)
app.include_router(users_router)
app.include_router(operators_router)
app.include_router(admin_router)
app.include_router(recharge_router)


# 🔄 Startup
@app.on_event("startup")
async def startup():
    print("🚀 Starting app...")
    await init_db()
    print("✅ Database ready")


# 🌐 Root
@app.get("/")
async def root():
    return {"message": "API is running"}