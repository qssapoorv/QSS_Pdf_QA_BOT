from fastapi.middleware.cors import CORSMiddleware

def setup_cors(app):
    """Configure CORS for frontend communication"""
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["http://localhost:3000"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
