# NGORA System Deployment Guide

## Prerequisites

### Backend Requirements
- Python 3.10+
- PostgreSQL 14+ with PostGIS extension
- Redis 6+ (for Celery and caching)
- Nginx or Apache (production)
- SSL Certificate (Let's Encrypt recommended)

### Frontend Requirements
- Node.js 18+
- npm or yarn

### Infrastructure
- Linux server (Ubuntu 22.04 LTS recommended)
- 4GB RAM minimum (8GB recommended)
- 50GB storage minimum
- Domain name with DNS configured

## Backend Deployment

### 1. Server Setup
```bash
# Update system
sudo apt update && sudo apt upgrade -y

# Install dependencies
sudo apt install -y python3-pip python3-venv python3-dev     postgresql postgresql-contrib postgis redis-server     nginx certbot python3-certbot-nginx git

# Create application user
sudo useradd -m -s /bin/bash ngora
sudo usermod -aG sudo ngora
```

### 2. Database Setup
```bash
# Switch to postgres user
sudo -u postgres psql

# Create database and user
CREATE DATABASE ngora_db;
CREATE USER ngora_user WITH PASSWORD 'secure_password_here';
GRANT ALL PRIVILEGES ON DATABASE ngora_db TO ngora_user;

# Enable PostGIS
\c ngora_db
CREATE EXTENSION postgis;
CREATE EXTENSION postgis_topology;

# Exit
\q
```

### 3. Application Setup
```bash
# Clone repository
git clone https://github.com/ngora/ngora-system.git /opt/ngora
cd /opt/ngora/backend

# Create virtual environment
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Create environment file
cat > .env << EOF
DEBUG=False
DJANGO_SECRET_KEY=$(openssl rand -base64 50)
DB_NAME=ngora_db
DB_USER=ngora_user
DB_PASSWORD=secure_password_here
DB_HOST=localhost
DB_PORT=5432
EMAIL_HOST=smtp.gmail.com
EMAIL_PORT=587
EMAIL_HOST_USER=ngora@example.com
EMAIL_HOST_PASSWORD=app_password
DEFAULT_FROM_EMAIL=ngora@example.com
CELERY_BROKER_URL=redis://localhost:6379/0
CELERY_RESULT_BACKEND=redis://localhost:6379/0
EOF

# Run migrations
python manage.py migrate

# Create superuser
python manage.py createsuperuser

# Collect static files
python manage.py collectstatic --noinput

# Create initial roles
python manage.py shell << 'PYEOF'
from apps.authentication.models import Role
roles = [
    ('employee', 'Employee'),
    ('supervisor', 'Supervisor'),
    ('hr_officer', 'HR Officer'),
    ('hr_manager', 'HR Manager'),
    ('finance_manager', 'Finance Manager'),
    ('director', 'Director'),
    ('ceo', 'CEO'),
    ('admin', 'System Admin'),
]
for name, display in roles:
    Role.objects.get_or_create(name=name, defaults={'description': display})
print('Roles created successfully')
PYEOF
```

### 4. Gunicorn Setup
```bash
# Create systemd service
sudo tee /etc/systemd/system/ngora.service << 'EOF'
[Unit]
Description=NGORA Django Application
After=network.target

[Service]
User=ngora
Group=ngora
WorkingDirectory=/opt/ngora/backend
Environment="PATH=/opt/ngora/backend/venv/bin"
EnvironmentFile=/opt/ngora/backend/.env
ExecStart=/opt/ngora/backend/venv/bin/gunicorn --workers 4 --bind 127.0.0.1:8000 config.wsgi:application

[Install]
WantedBy=multi-user.target
EOF

sudo systemctl daemon-reload
sudo systemctl enable ngora
sudo systemctl start ngora
```

### 5. Celery Setup
```bash
# Create Celery worker service
sudo tee /etc/systemd/system/ngora-worker.service << 'EOF'
[Unit]
Description=NGORA Celery Worker
After=network.target

[Service]
User=ngora
Group=ngora
WorkingDirectory=/opt/ngora/backend
Environment="PATH=/opt/ngora/backend/venv/bin"
EnvironmentFile=/opt/ngora/backend/.env
ExecStart=/opt/ngora/backend/venv/bin/celery -A config worker -l info

[Install]
WantedBy=multi-user.target
EOF

# Create Celery beat service
sudo tee /etc/systemd/system/ngora-beat.service << 'EOF'
[Unit]
Description=NGORA Celery Beat Scheduler
After=network.target

[Service]
User=ngora
Group=ngora
WorkingDirectory=/opt/ngora/backend
Environment="PATH=/opt/ngora/backend/venv/bin"
EnvironmentFile=/opt/ngora/backend/.env
ExecStart=/opt/ngora/backend/venv/bin/celery -A config beat -l info

[Install]
WantedBy=multi-user.target
EOF

sudo systemctl daemon-reload
sudo systemctl enable ngora-worker ngora-beat
sudo systemctl start ngora-worker ngora-beat
```

### 6. Nginx Configuration
```bash
sudo tee /etc/nginx/sites-available/ngora << 'EOF'
server {
    listen 80;
    server_name api.ngora.org;

    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }

    location /static/ {
        alias /opt/ngora/backend/staticfiles/;
    }

    location /media/ {
        alias /opt/ngora/backend/media/;
    }
}
EOF

sudo ln -s /etc/nginx/sites-available/ngora /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl restart nginx

# Setup SSL
sudo certbot --nginx -d api.ngora.org
```

## Frontend Deployment

### 1. Build
```bash
cd /opt/ngora/frontend

# Install dependencies
npm install

# Create production build
npm run build

# The build folder contains static files for deployment
```

### 2. Serve with Nginx
```bash
# Update Nginx configuration for frontend
sudo tee /etc/nginx/sites-available/ngora-frontend << 'EOF'
server {
    listen 80;
    server_name app.ngora.org;

    root /opt/ngora/frontend/build;
    index index.html;

    location / {
        try_files $uri $uri/ /index.html;
    }

    location /static/ {
        expires 1y;
        add_header Cache-Control "public, immutable";
    }
}
EOF

sudo ln -s /etc/nginx/sites-available/ngora-frontend /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl restart nginx

# Setup SSL
sudo certbot --nginx -d app.ngora.org
```

## Docker Deployment (Alternative)

### Docker Compose
```yaml
version: '3.8'

services:
  db:
    image: postgis/postgis:14-3.3
    environment:
      POSTGRES_DB: ngora_db
      POSTGRES_USER: ngora_user
      POSTGRES_PASSWORD: ${DB_PASSWORD}
    volumes:
      - postgres_data:/var/lib/postgresql/data
    ports:
      - "5432:5432"

  redis:
    image: redis:7-alpine
    ports:
      - "6379:6379"

  backend:
    build: ./backend
    environment:
      - DEBUG=False
      - DJANGO_SECRET_KEY=${DJANGO_SECRET_KEY}
      - DB_HOST=db
      - DB_NAME=ngora_db
      - DB_USER=ngora_user
      - DB_PASSWORD=${DB_PASSWORD}
      - CELERY_BROKER_URL=redis://redis:6379/0
    depends_on:
      - db
      - redis
    volumes:
      - ./backend:/app
      - staticfiles:/app/staticfiles
      - media:/app/media

  worker:
    build: ./backend
    command: celery -A config worker -l info
    environment:
      - DEBUG=False
      - DJANGO_SECRET_KEY=${DJANGO_SECRET_KEY}
      - DB_HOST=db
      - CELERY_BROKER_URL=redis://redis:6379/0
    depends_on:
      - db
      - redis

  beat:
    build: ./backend
    command: celery -A config beat -l info
    environment:
      - DEBUG=False
      - DJANGO_SECRET_KEY=${DJANGO_SECRET_KEY}
      - DB_HOST=db
      - CELERY_BROKER_URL=redis://redis:6379/0
    depends_on:
      - db
      - redis

  frontend:
    build: ./frontend
    ports:
      - "3000:80"
    depends_on:
      - backend

  nginx:
    image: nginx:alpine
    ports:
      - "80:80"
      - "443:443"
    volumes:
      - ./nginx/nginx.conf:/etc/nginx/nginx.conf
      - staticfiles:/var/www/static
      - media:/var/www/media
      - ./certbot/conf:/etc/letsencrypt
      - ./certbot/www:/var/www/certbot
    depends_on:
      - backend
      - frontend

volumes:
  postgres_data:
  staticfiles:
  media:
```

## Environment Variables

### Required
| Variable | Description | Example |
|----------|-------------|---------|
| DEBUG | Debug mode | False |
| DJANGO_SECRET_KEY | Secret key for Django | [generate] |
| DB_NAME | Database name | ngora_db |
| DB_USER | Database user | ngora_user |
| DB_PASSWORD | Database password | secure_pass |
| DB_HOST | Database host | localhost |
| DB_PORT | Database port | 5432 |

### Optional
| Variable | Description | Default |
|----------|-------------|---------|
| EMAIL_HOST | SMTP server | smtp.gmail.com |
| EMAIL_PORT | SMTP port | 587 |
| EMAIL_HOST_USER | SMTP username | - |
| EMAIL_HOST_PASSWORD | SMTP password | - |
| CELERY_BROKER_URL | Redis URL | redis://localhost:6379/0 |
| GEO_FENCE_DEFAULT_RADIUS | Default geo-fence radius | 200 |

## Monitoring

### Health Check
```bash
curl https://api.ngora.org/api/dashboard/health/
```

### Logs
```bash
# Django logs
sudo journalctl -u ngora -f

# Celery worker logs
sudo journalctl -u ngora-worker -f

# Nginx logs
sudo tail -f /var/log/nginx/access.log
sudo tail -f /var/log/nginx/error.log
```

### Backup
```bash
# Database backup
pg_dump -U ngora_user -h localhost ngora_db > backup_$(date +%Y%m%d).sql

# Media files backup
rsync -av /opt/ngora/backend/media/ /backup/media/
```

## Security Checklist
- [ ] Change default admin password
- [ ] Enable HTTPS with valid SSL certificate
- [ ] Configure firewall (ufw/iptables)
- [ ] Set strong database password
- [ ] Generate secure Django secret key
- [ ] Configure CORS properly
- [ ] Enable rate limiting
- [ ] Set up log monitoring
- [ ] Configure automatic security updates
- [ ] Disable DEBUG mode in production
- [ ] Set up fail2ban for SSH protection
- [ ] Regular security audits

## Troubleshooting

### Database Connection Issues
```bash
# Check PostgreSQL status
sudo systemctl status postgresql

# Check connection
psql -U ngora_user -h localhost -d ngora_db

# Check PostGIS extension
SELECT PostGIS_Version();
```

### Celery Not Processing Tasks
```bash
# Check Celery worker status
sudo systemctl status ngora-worker

# Restart Celery
sudo systemctl restart ngora-worker ngora-beat

# Check Redis
redis-cli ping
```

### Frontend Not Loading
```bash
# Check Nginx configuration
sudo nginx -t

# Check build files exist
ls -la /opt/ngora/frontend/build/

# Check Nginx error logs
sudo tail -f /var/log/nginx/error.log
```
