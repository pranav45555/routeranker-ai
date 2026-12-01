@echo off
echo =====================================================================
echo   RouteRanker AI - Starting on Local Wi-Fi Network
echo =====================================================================
echo.
echo Your Local Wi-Fi Network URL for Mentor (same Wi-Fi):
echo   http://192.168.1.6:8501
echo.
echo Local URL:
echo   http://localhost:8501
echo.
echo Starting Streamlit...
python -m streamlit run app.py --server.address 0.0.0.0 --server.port 8501
pause
