from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi.responses import HTMLResponse, RedirectResponse

from app.routes.user import router as user_router
from app.routes.calculation import router as calculation_router

from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

BASE_DIR = Path(__file__).resolve().parent

app = FastAPI(
    title="Calculations App",
    description=(
        "A calculator application with user authentication "
        "and profile management."
    ),
    version="1.0.0"
)

app.mount(
    "/static",
    StaticFiles(directory=BASE_DIR / "app" / "static"),
    name="static"
)

templates = Jinja2Templates(
    directory=BASE_DIR / "app" / "templates"
)


app.include_router(user_router)
app.include_router(calculation_router)

@app.get("/", include_in_schema=False)
def home():
    return RedirectResponse(url="/login")

@app.get(
    "/login",
    response_class=HTMLResponse,
    include_in_schema=False
)
def login_page(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="login.html"
    )

@app.get(
    "/register",
    response_class=HTMLResponse,
    include_in_schema=False
)
def register_page(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="register.html"
    )

@app.get(
    "/dashboard",
    response_class=HTMLResponse,
    include_in_schema=False
)
def dashboard_page(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="dashboard.html"
    )

@app.get("/health")
def health_check():
    return {"status": "healthy"}

@app.get(
    "/profile",
    response_class=HTMLResponse,
    include_in_schema=False
)
def profile_page(request: Request):

    return templates.TemplateResponse(
        request=request,
        name="profile.html"
    )

@app.exception_handler(RequestValidationError)
async def validation_exception_handler(
    request: Request,
    exc: RequestValidationError
):

    errors = []

    for error in exc.errors():

        errors.append({
            "loc": error["loc"],
            "msg": error["msg"],
            "type": error["type"]
        })

    return JSONResponse(
        status_code=422,
        content={"detail": errors}
    )