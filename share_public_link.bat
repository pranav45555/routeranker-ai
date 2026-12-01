@echo off
echo =====================================================================
echo   RouteRanker AI - Creating Free Public Internet Link for Mentor
echo =====================================================================
echo.
echo Step 1: Starting Streamlit in background on port 8501...
start "RouteRanker Streamlit" cmd /k "python -m streamlit run app.py --server.port 8501 --server.address 0.0.0.0"

echo Step 2: Generating Secure Public HTTPS Link via Localtunnel...
echo (Share the URL shown below with your mentor!)
echo.
npx localtunnel --port 8501
pause
