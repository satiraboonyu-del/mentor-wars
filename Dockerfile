FROM python:3.12-slim
WORKDIR /app
COPY demo.py thanks.js studio-demo.webp ./
COPY art34/ ./art34/
COPY upgrade34.py child34.js styling34.js ui34.js ui34.css ./
COPY gate29.py bridge.js sync128.py native.js league.py league.js league.css star128.gz heart78.py game78.gz ASSET*.webp ./
COPY live60-*.txt ./
COPY door61.py battle.py zero.py tvc.py recovery.html recovery_lobby.py index.html multiplayer.js server.py rules.json runway.py runway-network.js ./
COPY prototypes/campaign2-runway.html ./prototypes/
ENV MW_DB=/data/rooms.sqlite3
ENV PYTHONUNBUFFERED=1
CMD ["python", "server.py"]
