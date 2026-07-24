# Scripts

Start, stop, and build scripts for the app.

| Script | Platform | Purpose |
|--------|----------|---------|
| `build-frontend.sh` | macOS/Linux | Build Next.js static export into `backend/static/` |
| `start-mac.sh` | macOS | Build Docker image and run container |
| `start-linux.sh` | Linux | Build Docker image and run container |
| `start-windows.bat` | Windows | Build Docker image and run container |
| `stop-mac.sh` | macOS | Stop and remove container |
| `stop-linux.sh` | Linux | Stop and remove container |
| `stop-windows.bat` | Windows | Stop and remove container |

Container name: `pm-app`. Default port: `8000` (override with `PM_PORT`).

Docker builds the frontend inside the image; for local uvicorn without Docker, run `build-frontend.sh` first.
