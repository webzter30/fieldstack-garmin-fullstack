# Pi 5 Always-On Setup (Tailscale)

This runs FieldStack as one service on Pi 5:
- Flask API on port `3005`
- React app served by Flask from `flask-backend/build`
- Auto-start on boot + auto-restart on failure

## 1. Build frontend and sync into Flask

```bash
cd ~/Projects/flask_react_project
./deploy/sync_frontend_build.sh
```

## 2. Create backend env file

```bash
cd ~/Projects/flask_react_project/flask-backend
cp .env.example .env
```

Edit `.env` if needed (MQTT host/port, CORS origins, Flask port).

## 3. Install systemd service

```bash
sudo cp ~/Projects/flask_react_project/deploy/systemd/fieldstack.service /etc/systemd/system/fieldstack.service
sudo systemctl daemon-reload
sudo systemctl enable --now fieldstack.service
```

## 4. Verify

```bash
systemctl status fieldstack.service
journalctl -u fieldstack.service -f
```

## 5. Access from Tailnet

- `http://pi5.tail661e3d.ts.net:3005`
- `http://100.65.190.38:3005`
