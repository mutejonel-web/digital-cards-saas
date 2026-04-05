import uvicorn
import os
from dotenv import load_dotenv
from app.database import init_db

load_dotenv()

def main():
    """Run the FastAPI server"""
    
    print("Initializing database...")
    init_db()
    
    host = os.getenv("API_HOST", "0.0.0.0")
    port = int(os.getenv("API_PORT", 8000))
    
    print(f"Starting server on {host}:{port}")
    print(f"API Documentation available at http://localhost:{port}/docs")
    
    uvicorn.run(
        "app.main:app",
        host=host,
        port=port,
        reload=True,
        log_level="info"
    )

if __name__ == "__main__":
    main()
