import uvicorn 
from .api.main import create_app

def main():
    app = create_app()
    uvicorn.run(app, host="localhost", port=8000)

if __name__ == "__main__":
    main()