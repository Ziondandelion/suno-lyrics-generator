@echo off
chcp 65001 > nul
cd /d "%~dp0"
echo Starting SUNO Lyrics Generator...
python -m streamlit run app.py --server.port 8515 --browser.gatherUsageStats false
pause
