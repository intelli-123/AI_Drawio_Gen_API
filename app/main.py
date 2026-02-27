# app/main.py

import os
from dotenv import load_dotenv
from fastapi import FastAPI, Body, Request, HTTPException
from fastapi.responses import JSONResponse
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

# Import your agent handler
from app.agents import handle_user_input

# Load environment variables
load_dotenv()


# --- Configuration ---
APP_MODE = os.getenv("APP_MODE", "web").lower()

# --- FastAPI App Initialization ---
app = FastAPI(
    title="AI Diagram Generator",
    description="An intelligent agent that generates draw.io diagrams from text descriptions."
)

app.mount("/static", StaticFiles(directory="static"), name="static")

# This block allows your API to be called from any web page.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Setup for web mode
if APP_MODE == "web":
    templates = Jinja2Templates(directory="templates")

    @app.get("/", include_in_schema=False)
    async def read_root(request: Request):
        """Serves the main HTML page for the web interface."""
        return templates.TemplateResponse("index.html", {"request": request})

    @app.post("/chat", include_in_schema=False)
    def web_chat_endpoint(user_text: str = Body(..., embed=True)):
        """Endpoint for the web frontend to post diagram requests."""
        return handle_user_input(user_text)

# --- API Mode Endpoint ---
class DiagramRequest(BaseModel):
    description: str

if APP_MODE == "api":
    @app.post("/api/generate", response_model=dict)
    def api_generate_endpoint(request: DiagramRequest):
        """
        API endpoint to generate a draw.io diagram.
        Takes a JSON body with a 'description' field.
        Returns a JSON object with 'answer' and 'diagram_xml'.
        """
        try:
            result = handle_user_input(request.description)
            return JSONResponse(content=result)
        except Exception as e:
            raise HTTPException(status_code=500, detail=str(e))
else:
    # If in web mode, we can still show the API docs without it being active
    @app.post("/api/generate", response_model=dict, deprecated=True)
    def api_placeholder(request: DiagramRequest):
        """This endpoint is only active when APP_MODE is set to 'api' in the .env file."""
        raise HTTPException(
            status_code=404,
            detail="API mode is not enabled. Set APP_MODE=api in your .env file."
        )

# import os
# from dotenv import load_dotenv
# from fastapi import FastAPI, Body, Request, HTTPException
# from fastapi.responses import JSONResponse
# from fastapi.templating import Jinja2Templates
# from pydantic import BaseModel


# # Import your agent handler
# from app.agents import handle_user_input

# # Load environment variables
# load_dotenv()


# # --- Configuration ---
# APP_MODE = os.getenv("APP_MODE", "web").lower()

# # --- FastAPI App Initialization ---
# app = FastAPI(
#     title="AI Diagram Generator",
#     description="An intelligent agent that generates draw.io diagrams from text descriptions."
# )

# # Setup for web mode
# if APP_MODE == "web":
#     templates = Jinja2Templates(directory="templates")

#     @app.get("/", include_in_schema=False)
#     async def read_root(request: Request):
#         """Serves the main HTML page for the web interface."""
#         return templates.TemplateResponse("index.html", {"request": request})

#     @app.post("/chat", include_in_schema=False)
#     def web_chat_endpoint(user_text: str = Body(..., embed=True)):
#         """Endpoint for the web frontend to post diagram requests."""
#         return handle_user_input(user_text)

# # --- API Mode Endpoint ---
# class DiagramRequest(BaseModel):
#     description: str

# if APP_MODE == "api":
#     @app.post("/api/generate", response_model=dict)
#     def api_generate_endpoint(request: DiagramRequest):
#         """
#         API endpoint to generate a draw.io diagram.
#         Takes a JSON body with a 'description' field.
#         Returns a JSON object with 'answer' and 'diagram_xml'.
#         """
#         try:
#             result = handle_user_input(request.description)
#             return JSONResponse(content=result)
#         except Exception as e:
#             raise HTTPException(status_code=500, detail=str(e))
# else:
#     # If in web mode, we can still show the API docs without it being active
#     @app.post("/api/generate", response_model=dict, deprecated=True)
#     def api_placeholder(request: DiagramRequest):
#         """This endpoint is only active when APP_MODE is set to 'api' in the .env file."""
#         raise HTTPException(
#             status_code=404,
#             detail="API mode is not enabled. Set APP_MODE=api in your .env file."
#         )
