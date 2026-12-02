# Launch University Living PM Assignment MVP locally
Write-Host "Starting University Living PM Assignment MVP on http://127.0.0.1:8000 ..." -ForegroundColor Cyan
python -m uvicorn backend.app:app --host 127.0.0.1 --port 8000 --reload
