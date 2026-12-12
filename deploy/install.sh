#!/usr/bin/env bash
# Run on an Ubuntu 24.04 VM from the extracted project directory.
set -euo pipefail
if [ "$(id -u)" -ne 0 ]; then
    echo "Run with sudo bash deploy/install.sh"
    exit 1
fi
project_source="$(cd "$(dirname "$0")/.." && pwd)"
export DEBIAN_FRONTEND=noninteractive
apt-get update
apt-get install -y python3-venv postgresql nginx
systemctl enable --now postgresql
id scoutapp >/dev/null 2>&1 || useradd --system --create-home --shell /usr/sbin/nologin scoutapp
install -d -o scoutapp -g scoutapp /opt/soccer-scouting-hub
for item in main.py database.py setup_database.py migrate_stage3.py schema.sql seed.sql stage3.sql requirements.txt static; do
    cp -R "$project_source/$item" /opt/soccer-scouting-hub/
done
chown -R scoutapp:scoutapp /opt/soccer-scouting-hub
cd /opt/soccer-scouting-hub
runuser -u scoutapp -- python3 -m venv venv
runuser -u scoutapp -- venv/bin/pip install -r requirements.txt
if ! runuser -u postgres -- psql -Atc "SELECT 1 FROM pg_roles WHERE rolname='scoutapp'" | grep -q 1; then
    runuser -u postgres -- createuser scoutapp
fi
if ! runuser -u postgres -- psql -Atc "SELECT 1 FROM pg_database WHERE datname='soccer_scouting_hub'" | grep -q 1; then
    runuser -u postgres -- createdb -O scoutapp soccer_scouting_hub
fi
runuser -u scoutapp -- env PGHOST=/var/run/postgresql PGDATABASE=soccer_scouting_hub venv/bin/python setup_database.py
cat > /etc/systemd/system/soccer-scouting.service <<'SERVICE'
[Unit]
Description=Soccer Scouting Hub
After=network.target postgresql.service
Requires=postgresql.service

[Service]
User=scoutapp
WorkingDirectory=/opt/soccer-scouting-hub
Environment=PGHOST=/var/run/postgresql
Environment=PGDATABASE=soccer_scouting_hub
Environment=PYTHONDONTWRITEBYTECODE=1
ExecStart=/opt/soccer-scouting-hub/venv/bin/python -m uvicorn main:app --host 127.0.0.1 --port 8000
Restart=on-failure
RestartSec=3
NoNewPrivileges=true
PrivateTmp=true

[Install]
WantedBy=multi-user.target
SERVICE
cat > /etc/nginx/sites-available/soccer-scouting <<'NGINX'
server {
    listen 80 default_server;
    server_name _;
    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
NGINX
rm -f /etc/nginx/sites-enabled/default
ln -sf /etc/nginx/sites-available/soccer-scouting /etc/nginx/sites-enabled/soccer-scouting
nginx -t
systemctl daemon-reload
systemctl enable soccer-scouting nginx
systemctl restart soccer-scouting nginx
curl --retry 15 --retry-connrefused --retry-delay 1 -fsS http://127.0.0.1/api/positions
echo
echo "Application and PostgreSQL installed. Open the VM's public IP over HTTP."
