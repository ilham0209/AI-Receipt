cd /d "%~dp0"
start "Servis Python" cmd /k python -m uvicorn api_service:app --port 8000
start "Laman Web" cmd /k dotnet run --project web/AiResit.Web