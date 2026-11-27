import os
from waitress import serve
from app import app

if __name__ == "__main__":
    host = os.environ.get("HOST", "0.0.0.0")
    port = int(os.environ.get("PORT", "5000"))
    print(f"VetanStack Production WSGI Server running on http://127.0.0.1:{port} (LAN: http://{host}:{port})")
    serve(app, host=host, port=port, threads=8)
