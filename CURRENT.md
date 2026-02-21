# Flask + Garmin Project Status

Date: 2026-02-21

## Current state
- Ngrok dependencies removed from active frontend API calls.
- Frontend now uses `REACT_APP_API_BASE_URL` via `fieldstack-garmin-frontend/src/apiBase.js`.
- MQTT broker config moved to env vars with Tailscale-ready defaults in backend runtime files.
- Flask CORS updated for local + Tailscale origins (env-overridable with `CORS_ALLOWED_ORIGINS`).
- Flask serves React build from `flask-backend/build` on port `3005`.
- `systemd` service created and installed: `fieldstack.service` (enabled, auto-restart on boot).
- Service currently running and reachable at:
- `http://pi5.tail661e3d.ts.net:3005`
- `http://100.65.190.38:3005`

## Runtime notes
- MQTT broker host in `.env` is set to Pi4 Tailscale IP `100.120.221.69` for reliability.
- Telemetry/log cache files are actively changing while services run:
- `flask-backend/mqtt_cache.json`
- `flask-backend/taco_telemetry_data.csv`
