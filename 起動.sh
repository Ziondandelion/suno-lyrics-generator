#!/bin/bash
cd "$(dirname "$0")"
echo "SUNO Lyrics Generator を起動中..."
python3 -m streamlit run app.py --server.port 8515 --browser.gatherUsageStats false
