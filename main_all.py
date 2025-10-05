from fastapi import FastAPI
from controllers.auth_signup_controller.authentication import router as auth_router
from controllers.auth_signup_controller.signup import router as signup_router
from controllers.device_controller.devices import router as device_router
# from controllers.organisation_controller import organisations as organisation_router
from controllers.command_controller.commands import router as command_router
from controllers.profile_controller.profiles import router as profile_router
from controllers.group_controller.groups import router as group_router
from controllers.user_controller.users import router as user_router
from controllers.web_socket_controller.web_socket import router as socket_router
from controllers.telemetry_controller.telemetry import router as telemetry_router

from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
import defaults

app = FastAPI()

# Auth
app.include_router(auth_router)
app.include_router(signup_router)

# Devices
app.include_router(profile_router)
app.include_router(device_router)
app.include_router(command_router)

# Telemetry
# app.include_router(telemetry_router)

# Organisations
# app.include_router(organisation_router)

# Groups
app.include_router(group_router)

# Users
app.include_router(user_router)

# Web Socket
app.include_router(socket_router)


# Mount the "public" folder as a static directory.
app.mount("/ws_test", StaticFiles(directory="public"), name="public")


@app.get("/health")
async def read_health():
    return {"status": "ok"}

# Enable CORS for all routes
app.add_middleware(
    CORSMiddleware,
    allow_origins=["https://ezy-next-frontend-498807929429.us-central1.run.app"," https://test.mdm.studio"," http://localhost:3000", "http://localhost:8000","https://ezy-api-service-dev-498807929429.us-central1.run.app"],  # Replace with your frontend's URL or use "*" to allow all origins
    allow_credentials=True,
    allow_methods=["*"],  # You can specify specific HTTP methods (e.g., ["GET", "POST"])
    allow_headers=["*"],  # You can specify specific HTTP headers
)


defaults.set_application_defaults()

