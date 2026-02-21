# Next Actions

Date: 2026-02-21

## Immediate
- Confirm remote access from another Tailnet device to `http://pi5.tail661e3d.ts.net:3005`.
- Verify live pages: `/`, `/MqttData`, `/latest-telemetry`, `/telemetry-map`.
- Keep `flask-backend/.env` under local control only (do not commit secrets).

## Deployment workflow
- After frontend code changes, run `./deploy/sync_frontend_build.sh`.
- Restart service after backend/env changes: `sudo systemctl restart fieldstack.service`.
- Check health/logs:
- `systemctl status fieldstack.service`
- `journalctl -u fieldstack.service -f`

## Hardening
- Add a small deploy script to automate: git pull -> frontend build sync -> service restart.
- Add basic uptime/health monitoring endpoint check for `/test`.
- Decide if root route `/` should stay Garmin-first or switch to telemetry-first.

## Git hygiene
- Exclude high-churn runtime files from commits where appropriate:
- `flask-backend/cache.json`
- `flask-backend/mqtt_cache.json`
- `flask-backend/taco_telemetry_data.csv`
