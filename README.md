<<<<<<< HEAD
# NGORA Enterprise Management System

A comprehensive web-based enterprise management platform built with Django REST Framework and React.js, designed to manage Human Resources, Attendance with GPS geo-fencing, Activity Planning, Finance, Vehicle Fleet, and multi-level approval workflows with strict Separation of Duties.

## System Architecture

```
┌─────────────────┐     ┌─────────────────┐     ┌─────────────────┐
│   React.js      │────▶│  Django REST    │────▶│   PostgreSQL    │
│   Frontend      │◄────│   API Backend   │◄────│   + PostGIS     │
│                 │ JWT   │                 │       │                 │
└─────────────────┘     └─────────────────┘     └─────────────────┘
                              │
                              ▼
                        ┌─────────────────┐
                        │     Redis     │
                        │  (Celery/Cache) │
                        └─────────────────┘
```

## Features

### Core Modules

| Module | Description | Key Features |
|--------|-------------|--------------|
| **Authentication** | JWT-based auth with RBAC | OTP password reset, session management, login audit |
| **HR Management** | Employee lifecycle | Creation (HR Officer) → Approval (HR Manager), separation of duties |
| **Attendance** | GPS-based check-in/out | Geo-fencing for 28 offices, late/early detection, leave management |
| **Reports** | Weekly/Monthly reports | Draft → Supervisor → Director → CEO approval chain |
| **Activities** | Project management | Full lifecycle with budget, staff, vehicle auto-assignment |
| **Finance** | Payment processing | Multi-level approval: Finance → Director → CEO |
| **Vehicles** | Fleet management | Auto-assignment logic, maintenance tracking, trip logs |
| **Dashboards** | Role-based analytics | Employee, Supervisor, Director, CEO, HR, Finance dashboards |
| **Audit** | Comprehensive logging | Every action tracked: user, action, timestamp, before/after state |

### Separation of Duties

```
Data Entry        → Employee / HR Officer
Validation        → Supervisor / HR Officer
Financial         → Finance Manager
Strategic         → Director
Final Approval    → CEO
```

**Enforcement Rules:**
- No self-approval
- All changes logged with immutable audit trail
- Approval chain mandatory for all transactions
- Role-based access control at module level

## Technology Stack

### Backend
- **Framework**: Django 4.2 + Django REST Framework
- **Database**: PostgreSQL 14+ with PostGIS extension
- **Authentication**: JWT (SimpleJWT) with refresh token rotation
- **Task Queue**: Celery + Redis
- **API Documentation**: drf-yasg (Swagger/OpenAPI)
- **Geo-spatial**: GeoDjango + PostGIS

### Frontend
- **Framework**: React 19 + React Router 7
- **UI Library**: Bootstrap 5 + React Bootstrap
- **State Management**: Zustand + React Query
- **Maps**: React Leaflet + OpenStreetMap
- **Charts**: Recharts
- **Notifications**: React Toastify

### Infrastructure
- **Web Server**: Nginx
- **Application Server**: Gunicorn
- **SSL**: Let's Encrypt
- **Container**: Docker + Docker Compose (optional)

## Project Structure

```
ngora_system/
├── backend/
│   ├── config/              # Django settings, URLs, WSGI/ASGI
│   ├── apps/
│   │   ├── authentication/  # User management, JWT, RBAC
│   │   ├── hr/              # Employee management, documents
│   │   ├── attendance/      # GPS check-in, offices, leave
│   │   ├── reports/         # Weekly/monthly reports
│   │   ├── activities/      # Project lifecycle, approvals
│   │   ├── finance/         # Payments, budgets, expenses
│   │   ├── vehicles/        # Fleet, drivers, assignments
│   │   ├── notifications/   # Email, push notifications
│   │   ├── audit/           # Logging middleware, security
│   │   └── dashboard/       # Analytics endpoints
│   ├── manage.py
│   └── requirements.txt
├── frontend/
│   ├── public/              # Static assets
│   ├── src/
│   │   ├── components/      # React components
│   │   │   ├── Layout/      # Navbar, Sidebar, DashboardLayout
│   │   │   ├── Auth/        # Login, ProtectedRoute
│   │   │   ├── HR/          # EmployeeList, EmployeeForm, EmployeeDetail
│   │   │   ├── Attendance/  # CheckIn, AttendanceLog, OfficeMap
│   │   │   ├── Reports/     # ReportList, ReportForm, ReportReview
│   │   │   ├── Activities/  # ActivityList, ActivityForm, ActivityApproval
│   │   │   ├── Finance/     # PaymentList, BudgetTracker
│   │   │   ├── Vehicles/    # VehicleList, VehicleAssignment
│   │   │   ├── Dashboard/   # Role-based dashboards
│   │   │   └── Common/      # DataTable, StatusBadge, ApprovalChain
│   │   ├── services/        # API service layers
│   │   ├── context/           # AuthContext, NotificationContext
│   │   ├── utils/           # Constants, helpers
│   │   ├── App.js
│   │   └── index.js
│   └── package.json
└── docs/
    ├── API_DOCUMENTATION.md   # Complete API reference
    ├── DEPLOYMENT_GUIDE.md    # Production deployment
    └── DATABASE_SCHEMA.md     # Database design
```

## Quick Start

### Prerequisites
- Python 3.10+
- Node.js 18+
- PostgreSQL 14+ with PostGIS
- Redis 6+

### Backend Setup

```bash
cd backend
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt

# Create .env file
cp .env.example .env
# Edit .env with your database credentials

# Run migrations
python manage.py migrate

# Create superuser
python manage.py createsuperuser

# Create initial roles
python manage.py shell -c "
from apps.authentication.models import Role
roles = [('employee','Employee'),('supervisor','Supervisor'),('hr_officer','HR Officer'),('hr_manager','HR Manager'),('finance_manager','Finance Manager'),('director','Director'),('ceo','CEO'),('admin','System Admin')]
for name, desc in roles:
    Role.objects.get_or_create(name=name, defaults={'description': desc})
print('Roles created')
"

# Start development server
python manage.py runserver
```

### Frontend Setup

```bash
cd frontend
npm install
npm start
```

The application will be available at `http://localhost:3000` with the API proxying to `http://localhost:8000`.

## API Documentation

Once the backend is running, access the interactive API documentation at:
- Swagger UI: `http://localhost:8000/api/docs/`
- ReDoc: `http://localhost:8000/api/redoc/`

## Deployment

See [DEPLOYMENT_GUIDE.md](docs/DEPLOYMENT_GUIDE.md) for complete production deployment instructions including:
- Server setup (Ubuntu 22.04)
- PostgreSQL + PostGIS configuration
- Nginx + Gunicorn setup
- SSL with Let's Encrypt
- Docker Compose deployment
- Monitoring and backups

## Database Schema

See [DATABASE_SCHEMA.md](docs/DATABASE_SCHEMA.md) for complete database design including:
- All table definitions with constraints
- Index strategies for performance
- Relationship diagrams
- Trigger definitions
- Audit trail implementation

## Security Features

- **JWT Authentication**: Access tokens (8h) + Refresh tokens (7d) with rotation
- **RBAC**: 8 distinct roles with module-level permissions
- **Separation of Duties**: No single user controls full process
- **Audit Trail**: Every action logged with before/after state
- **Password Security**: Minimum 8 chars, OTP reset, failed attempt tracking
- **Rate Limiting**: 100/day anonymous, 1000/day authenticated
- **CORS**: Configurable cross-origin policies
- **Input Sanitization**: Sensitive field redaction in logs
- **Session Management**: Track active sessions, revoke capability

## User Roles & Permissions

| Role | Create Employee | Approve Employee | Approve Finance | Approve Strategic | Final Approval | System Config |
|------|----------------|------------------|-----------------|-------------------|----------------|---------------|
| Employee | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ |
| Supervisor | ❌ | ❌ | ❌ | ✅ (team) | ❌ | ❌ |
| HR Officer | ✅ | ❌ | ❌ | ❌ | ❌ | ❌ |
| HR Manager | ✅ | ✅ | ❌ | ❌ | ❌ | ❌ |
| Finance Manager | ❌ | ❌ | ✅ | ❌ | ❌ | ❌ |
| Director | ❌ | ❌ | ❌ | ✅ | ❌ | ❌ |
| CEO | ❌ | ❌ | ❌ | ❌ | ✅ | ❌ |
| Admin | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |

## Development

### Running Tests
```bash
# Backend
cd backend
python manage.py test

# Frontend
cd frontend
npm test
```

### Code Style
- Backend: PEP 8 with Django conventions
- Frontend: ESLint with React hooks rules

## License

Proprietary - NGORA Organization

## Support

For technical support or feature requests, contact the IT department.
=======
# ngora-system
>>>>>>> 534a1e11404827839dbe0a2b3590f169d9bf8ae6
