from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from database import engine, Base
from routers import auth, courts, slots, orders, admin, statistics

app = FastAPI(title="羽毛球场馆管理系统", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

Base.metadata.create_all(bind=engine)

app.include_router(auth.router, prefix="/api/auth", tags=["认证"])
app.include_router(courts.router, prefix="/api/courts", tags=["场地管理"])
app.include_router(slots.router, prefix="/api/slots", tags=["时段配置"])
app.include_router(orders.router, prefix="/api/orders", tags=["订单管理"])
app.include_router(admin.router, prefix="/api/admin", tags=["管理员功能"])
app.include_router(statistics.router, prefix="/api/statistics", tags=["营收统计"])

@app.get("/")
def root():
    return {"message": "羽毛球场馆管理系统API服务运行中"}
