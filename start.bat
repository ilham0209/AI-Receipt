cd /d "%~dp0"
start "Servis Python" cmd /k python -m uvicorn servis:app --port 8000
start "Laman Web" cmd /k dotnet run --project web/AiResit.Web