# GestureOS Setup Script (Windows)
# Run this script from the gesture-os directory

Write-Host "=== GestureOS Setup ===" -ForegroundColor Cyan

# Backend setup
Write-Host "`n[1/4] Setting up Python backend..." -ForegroundColor Yellow
python -m venv backend\venv
if ($?) {
    & ".\backend\venv\Scripts\pip" install -r backend\requirements.txt
    Write-Host "  Backend dependencies installed." -ForegroundColor Green
} else {
    Write-Host "  Failed to create venv. Ensure Python 3.10+ is installed." -ForegroundColor Red
    exit 1
}

# Frontend setup
Write-Host "`n[2/4] Setting up Node.js frontend..." -ForegroundColor Yellow
Set-Location -Path "frontend"
npm install
if ($?) {
    Write-Host "  Frontend dependencies installed." -ForegroundColor Green
} else {
    Write-Host "  npm install failed. Ensure Node.js 18+ is installed." -ForegroundColor Red
    exit 1
}
Set-Location -Path ".."

Write-Host "`n[3/4] Setup complete!" -ForegroundColor Green
Write-Host "`n[4/4] To run the application:" -ForegroundColor Yellow
Write-Host ""
Write-Host "  Terminal 1 (Backend):" -ForegroundColor Cyan
Write-Host "    .\backend\venv\Scripts\python -m uvicorn backend.main:app --reload --host 0.0.0.0 --port 8000" -ForegroundColor White
Write-Host ""
Write-Host "    OR (simpler, from project root):" -ForegroundColor Cyan
Write-Host "    .\backend\venv\Scripts\python run.py" -ForegroundColor White
Write-Host ""
Write-Host "  Terminal 2 (Frontend):" -ForegroundColor Cyan
Write-Host "    cd frontend" -ForegroundColor White
Write-Host "    npm run dev" -ForegroundColor White
Write-Host ""
Write-Host "  Open: http://localhost:5173" -ForegroundColor Cyan
