# NGORA System Database Schema

## Overview
The NGORA system uses PostgreSQL with PostGIS extension for geospatial data support.

## Core Tables

### Authentication

#### users
| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| id | UUID | PK | Unique identifier |
| email | VARCHAR(255) | Unique, Not Null | User email |
| username | VARCHAR(150) | Unique, Not Null | Username |
| first_name | VARCHAR(150) | Not Null | First name |
| last_name | VARCHAR(150) | Not Null | Last name |
| phone_number | VARCHAR(20) | | Phone number |
| is_active | BOOLEAN | Default True | Account status |
| is_staff | BOOLEAN | Default False | Staff status |
| is_superuser | BOOLEAN | Default False | Superuser status |
| date_joined | TIMESTAMP | Auto | Join date |
| last_login | TIMESTAMP | | Last login |
| department | VARCHAR(100) | | Department |
| failed_login_attempts | INTEGER | Default 0 | Failed attempts |
| locked_until | TIMESTAMP | | Lock expiry |
| mfa_enabled | BOOLEAN | Default False | MFA status |
| mfa_secret | VARCHAR(255) | | MFA secret |

#### roles
| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| id | UUID | PK | Unique identifier |
| name | VARCHAR(50) | Unique, Not Null | Role name |
| description | TEXT | | Role description |
| permissions | JSONB | Default {} | Module permissions |
| created_at | TIMESTAMP | Auto | Creation date |

#### user_roles
| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| id | UUID | PK | Unique identifier |
| user_id | UUID | FK(users) | User reference |
| role_id | UUID | FK(roles) | Role reference |
| assigned_by | UUID | FK(users) | Assigner |
| assigned_at | TIMESTAMP | Auto | Assignment date |
| expires_at | TIMESTAMP | | Expiry date |
| is_primary | BOOLEAN | Default False | Primary role |

### HR Module

#### departments
| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| id | UUID | PK | Unique identifier |
| name | VARCHAR(100) | Unique, Not Null | Department name |
| code | VARCHAR(20) | Unique, Not Null | Department code |
| description | TEXT | | Description |
| director_id | UUID | FK(users) | Department director |
| parent_department_id | UUID | FK(departments) | Parent department |
| is_active | BOOLEAN | Default True | Status |
| created_at | TIMESTAMP | Auto | Creation date |

#### employees
| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| id | UUID | PK | Unique identifier |
| user_id | UUID | FK(users) | Linked user account |
| employee_number | VARCHAR(50) | Unique, Not Null | Employee ID |
| first_name | VARCHAR(150) | Not Null | First name |
| last_name | VARCHAR(150) | Not Null | Last name |
| other_names | VARCHAR(150) | | Other names |
| date_of_birth | DATE | Not Null | DOB |
| gender | VARCHAR(20) | Not Null | Gender |
| national_id | VARCHAR(50) | Unique, Not Null | National ID |
| passport_number | VARCHAR(50) | | Passport |
| marital_status | VARCHAR(20) | | Marital status |
| phone_primary | VARCHAR(20) | Not Null | Primary phone |
| phone_secondary | VARCHAR(20) | | Secondary phone |
| email_personal | VARCHAR(255) | | Personal email |
| address | TEXT | Not Null | Address |
| emergency_contact_name | VARCHAR(150) | Not Null | Emergency contact |
| emergency_contact_phone | VARCHAR(20) | Not Null | Emergency phone |
| emergency_contact_relation | VARCHAR(50) | Not Null | Relation |
| department_id | UUID | FK(departments) | Department |
| job_title | VARCHAR(150) | Not Null | Job title |
| employment_type | VARCHAR(50) | Not Null | Type |
| employment_status | VARCHAR(20) | Default 'active' | Status |
| date_joined | DATE | Not Null | Join date |
| contract_end_date | DATE | | Contract end |
| supervisor_id | UUID | FK(users) | Supervisor |
| salary_grade | VARCHAR(20) | | Salary grade |
| basic_salary | DECIMAL(12,2) | | Basic salary |
| allowances | JSONB | Default {} | Allowances |
| bank_name | VARCHAR(100) | | Bank name |
| bank_account | VARCHAR(50) | | Bank account |
| primary_office_id | UUID | FK(offices) | Primary office |
| secondary_office_id | UUID | FK(offices) | Secondary office |
| approval_status | VARCHAR(20) | Default 'draft' | Approval status |
| created_by_id | UUID | FK(users) | Creator |
| created_at | TIMESTAMP | Auto | Creation date |
| updated_by_id | UUID | FK(users) | Updater |
| updated_at | TIMESTAMP | Auto | Update date |
| approved_by_id | UUID | FK(users) | Approver |
| approved_at | TIMESTAMP | | Approval date |

#### employee_documents
| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| id | UUID | PK | Unique identifier |
| employee_id | UUID | FK(employees) | Employee |
| document_type | VARCHAR(30) | Not Null | Document type |
| title | VARCHAR(255) | Not Null | Title |
| file | VARCHAR(255) | Not Null | File path |
| description | TEXT | | Description |
| uploaded_by_id | UUID | FK(users) | Uploader |
| uploaded_at | TIMESTAMP | Auto | Upload date |
| is_confidential | BOOLEAN | Default False | Confidential |

#### hr_actions_log
| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| id | UUID | PK | Unique identifier |
| employee_id | UUID | FK(employees) | Employee |
| action_type | VARCHAR(30) | Not Null | Action type |
| performed_by_id | UUID | FK(users) | Performer |
| performed_at | TIMESTAMP | Auto | Action date |
| old_values | JSONB | | Previous state |
| new_values | JSONB | | New state |
| notes | TEXT | | Notes |
| ip_address | INET | | IP address |

### Attendance Module

#### offices
| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| id | UUID | PK | Unique identifier |
| name | VARCHAR(150) | Not Null | Office name |
| code | VARCHAR(20) | Unique, Not Null | Office code |
| address | TEXT | Not Null | Address |
| district | VARCHAR(100) | Not Null | District |
| region | VARCHAR(100) | Not Null | Region |
| location | GEOMETRY(Point, 4326) | Not Null | GPS coordinates |
| radius | INTEGER | Default 200 | Geo-fence radius (meters) |
| contact_phone | VARCHAR(20) | | Contact phone |
| contact_email | VARCHAR(255) | | Contact email |
| is_active | BOOLEAN | Default True | Status |
| operating_hours_start | TIME | Default '08:00' | Opening time |
| operating_hours_end | TIME | Default '17:00' | Closing time |
| timezone | VARCHAR(50) | Default 'Africa/Kigali' | Timezone |
| created_at | TIMESTAMP | Auto | Creation date |

#### employee_office_assignments
| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| id | UUID | PK | Unique identifier |
| employee_id | UUID | FK(employees) | Employee |
| office_id | UUID | FK(offices) | Office |
| is_primary | BOOLEAN | Default False | Primary office |
| assigned_from | DATE | Auto | Start date |
| assigned_until | DATE | | End date |
| assigned_by_id | UUID | FK(users) | Assigner |

#### attendance_logs
| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| id | UUID | PK | Unique identifier |
| employee_id | UUID | FK(employees) | Employee |
| check_type | VARCHAR(20) | Not Null | check_in/check_out |
| timestamp | TIMESTAMP | Auto | Check time |
| date | DATE | Auto | Check date |
| latitude | DECIMAL(10,8) | Not Null | GPS latitude |
| longitude | DECIMAL(11,8) | Not Null | GPS longitude |
| location | GEOMETRY(Point, 4326) | | Geo point |
| accuracy | FLOAT | | GPS accuracy |
| altitude | FLOAT | | Altitude |
| detected_office_id | UUID | FK(offices) | Detected office |
| assigned_office_id | UUID | FK(offices) | Assigned office |
| distance_from_office | FLOAT | | Distance (meters) |
| status | VARCHAR(20) | Default 'absent' | Status |
| is_valid | BOOLEAN | Default False | Valid check |
| device_id | VARCHAR(255) | | Device ID |
| device_type | VARCHAR(50) | | Device type |
| ip_address | INET | | IP address |
| scheduled_time | TIME | | Scheduled time |
| time_difference_minutes | INTEGER | | Late/early minutes |
| approved_by_id | UUID | FK(users) | Approver |
| approval_notes | TEXT | | Notes |
| photo | VARCHAR(255) | | Photo evidence |
| notes | TEXT | | Notes |

#### attendance_summaries
| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| id | UUID | PK | Unique identifier |
| employee_id | UUID | FK(employees) | Employee |
| date | DATE | Not Null | Summary date |
| check_in_time | TIME | | Check-in time |
| check_out_time | TIME | | Check-out time |
| hours_worked | DECIMAL(5,2) | Default 0 | Hours worked |
| is_present | BOOLEAN | Default False | Present |
| is_late | BOOLEAN | Default False | Late |
| late_minutes | INTEGER | Default 0 | Late minutes |
| is_early_departure | BOOLEAN | Default False | Early departure |
| primary_status | VARCHAR(20) | Default 'absent' | Status |
| office_visits | INTEGER | Default 0 | Visit count |
| leave_type | VARCHAR(50) | | Leave type |

#### leave_requests
| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| id | UUID | PK | Unique identifier |
| employee_id | UUID | FK(employees) | Employee |
| leave_type | VARCHAR(20) | Not Null | Leave type |
| start_date | DATE | Not Null | Start date |
| end_date | DATE | Not Null | End date |
| days_requested | INTEGER | Not Null | Days requested |
| reason | TEXT | Not Null | Reason |
| supporting_document | VARCHAR(255) | | Document |
| status | VARCHAR(30) | Default 'pending' | Status |
| supervisor_id | UUID | FK(users) | Supervisor |
| supervisor_approved_at | TIMESTAMP | | Approval date |
| supervisor_notes | TEXT | | Notes |
| hr_manager_id | UUID | FK(users) | HR Manager |
| hr_approved_at | TIMESTAMP | | HR approval |
| hr_notes | TEXT | | HR notes |
| created_at | TIMESTAMP | Auto | Creation date |

### Reports Module

#### employee_reports
| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| id | UUID | PK | Unique identifier |
| employee_id | UUID | FK(employees) | Employee |
| report_type | VARCHAR(20) | Not Null | Type |
| period_start | DATE | Not Null | Start date |
| period_end | DATE | Not Null | End date |
| title | VARCHAR(255) | Not Null | Title |
| summary | TEXT | Not Null | Summary |
| tasks_completed | TEXT | | Tasks |
| challenges | TEXT | | Challenges |
| achievements | TEXT | | Achievements |
| next_week_plan | TEXT | | Next plan |
| kpis_achieved | JSONB | Default {} | KPIs |
| performance_analysis | TEXT | | Analysis |
| recommendations | TEXT | | Recommendations |
| hours_worked | DECIMAL(6,2) | | Hours |
| tasks_count | INTEGER | Default 0 | Task count |
| meetings_attended | INTEGER | Default 0 | Meeting count |
| status | VARCHAR(30) | Default 'draft' | Status |
| submitted_at | TIMESTAMP | | Submission date |
| supervisor_id | UUID | FK(users) | Supervisor |
| supervisor_reviewed_at | TIMESTAMP | | Review date |
| supervisor_comments | TEXT | | Comments |
| supervisor_rating | INTEGER | | Rating |
| director_id | UUID | FK(users) | Director |
| director_reviewed_at | TIMESTAMP | | Review date |
| director_comments | TEXT | | Comments |
| director_rating | INTEGER | | Rating |
| ceo_id | UUID | FK(users) | CEO |
| ceo_approved_at | TIMESTAMP | | Approval date |
| ceo_comments | TEXT | | Comments |
| created_at | TIMESTAMP | Auto | Creation date |
| updated_at | TIMESTAMP | Auto | Update date |

#### report_reviews
| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| id | UUID | PK | Unique identifier |
| report_id | UUID | FK(employee_reports) | Report |
| reviewer_id | UUID | FK(users) | Reviewer |
| review_level | VARCHAR(20) | Not Null | Level |
| action | VARCHAR(20) | Not Null | Action |
| comments | TEXT | Not Null | Comments |
| rating | INTEGER | | Rating |
| reviewed_at | TIMESTAMP | Auto | Review date |

#### report_files
| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| id | UUID | PK | Unique identifier |
| report_id | UUID | FK(employee_reports) | Report |
| file | VARCHAR(255) | Not Null | File path |
| title | VARCHAR(255) | Not Null | Title |
| description | TEXT | | Description |
| uploaded_by_id | UUID | FK(users) | Uploader |
| uploaded_at | TIMESTAMP | Auto | Upload date |

### Activities Module

#### activities
| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| id | UUID | PK | Unique identifier |
| activity_number | VARCHAR(50) | Unique, Not Null | Activity ID |
| title | VARCHAR(255) | Not Null | Title |
| description | TEXT | Not Null | Description |
| purpose | TEXT | Not Null | Purpose |
| location | VARCHAR(255) | Not Null | Location |
| location_coordinates | VARCHAR(100) | | GPS coordinates |
| start_date | DATE | Not Null | Start date |
| end_date | DATE | Not Null | End date |
| priority | VARCHAR(20) | Default 'medium' | Priority |
| activity_type | VARCHAR(50) | Not Null | Type |
| total_budget | DECIMAL(12,2) | Not Null | Total budget |
| budget_breakdown | JSONB | Default {} | Breakdown |
| requires_transport | BOOLEAN | Default False | Needs transport |
| vehicle_assigned_id | UUID | FK(vehicles) | Assigned vehicle |
| driver_assigned_id | UUID | FK(drivers) | Assigned driver |
| status | VARCHAR(30) | Default 'draft' | Status |
| supervisor_id | UUID | FK(users) | Supervisor |
| supervisor_approved_at | TIMESTAMP | | Approval date |
| supervisor_comments | TEXT | | Comments |
| finance_manager_id | UUID | FK(users) | Finance Manager |
| finance_reviewed_at | TIMESTAMP | | Review date |
| finance_comments | TEXT | | Comments |
| budget_approved | DECIMAL(12,2) | | Approved budget |
| director_id | UUID | FK(users) | Director |
| director_approved_at | TIMESTAMP | | Approval date |
| director_comments | TEXT | | Comments |
| ceo_id | UUID | FK(users) | CEO |
| ceo_approved_at | TIMESTAMP | | Approval date |
| ceo_comments | TEXT | | Comments |
| actual_start_date | TIMESTAMP | | Actual start |
| actual_end_date | TIMESTAMP | | Actual end |
| completion_percentage | INTEGER | Default 0 | Completion % |
| created_by_id | UUID | FK(users) | Creator |
| created_at | TIMESTAMP | Auto | Creation date |
| updated_at | TIMESTAMP | Auto | Update date |

### Finance Module

#### payments
| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| id | UUID | PK | Unique identifier |
| payment_number | VARCHAR(50) | Unique, Not Null | Payment ID |
| payment_type | VARCHAR(20) | Not Null | Type |
| title | VARCHAR(255) | Not Null | Title |
| description | TEXT | Not Null | Description |
| amount | DECIMAL(12,2) | Not Null | Amount |
| currency | VARCHAR(3) | Default 'RWF' | Currency |
| employee_id | UUID | FK(employees) | Employee |
| activity_id | UUID | FK(activities) | Activity |
| vendor_name | VARCHAR(255) | | Vendor |
| bank_name | VARCHAR(100) | | Bank |
| bank_account | VARCHAR(50) | | Account |
| bank_swift | VARCHAR(20) | | SWIFT |
| status | VARCHAR(30) | Default 'pending' | Status |
| requested_by_id | UUID | FK(users) | Requester |
| requested_at | TIMESTAMP | Auto | Request date |
| finance_manager_id | UUID | FK(users) | Finance Manager |
| finance_reviewed_at | TIMESTAMP | | Review date |
| finance_comments | TEXT | | Comments |
| director_id | UUID | FK(users) | Director |
| director_approved_at | TIMESTAMP | | Approval date |
| director_comments | TEXT | | Comments |
| ceo_id | UUID | FK(users) | CEO |
| ceo_approved_at | TIMESTAMP | | Approval date |
| ceo_comments | TEXT | | Comments |
| processed_by_id | UUID | FK(users) | Processor |
| processed_at | TIMESTAMP | | Process date |
| transaction_reference | VARCHAR(100) | | Reference |
| proof_of_payment | VARCHAR(255) | | Proof file |
| proof_uploaded_at | TIMESTAMP | | Upload date |
| proof_uploaded_by_id | UUID | FK(users) | Uploader |
| verified_by_id | UUID | FK(users) | Verifier |
| verified_at | TIMESTAMP | | Verify date |
| created_at | TIMESTAMP | Auto | Creation date |
| updated_at | TIMESTAMP | Auto | Update date |

### Vehicles Module

#### vehicles
| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| id | UUID | PK | Unique identifier |
| registration_number | VARCHAR(50) | Unique, Not Null | Registration |
| make | VARCHAR(100) | Not Null | Make |
| model | VARCHAR(100) | Not Null | Model |
| year | INTEGER | Not Null | Year |
| color | VARCHAR(50) | | Color |
| vehicle_type | VARCHAR(50) | Not Null | Type |
| category | VARCHAR(20) | Default 'pool' | Category |
| fuel_type | VARCHAR(20) | Default 'petrol' | Fuel |
| seating_capacity | INTEGER | Default 5 | Seats |
| cargo_capacity | DECIMAL(8,2) | | Cargo (kg) |
| status | VARCHAR(20) | Default 'available' | Status |
| current_mileage | DECIMAL(10,2) | Default 0 | Mileage |
| assigned_driver_id | UUID | FK(drivers) | Driver |
| assigned_office_id | UUID | FK(offices) | Office |
| insurance_expiry | DATE | Not Null | Insurance expiry |
| inspection_date | DATE | Not Null | Inspection |
| next_service_due | DATE | Not Null | Next service |
| purchase_date | DATE | | Purchase date |
| purchase_price | DECIMAL(12,2) | | Purchase price |
| notes | TEXT | | Notes |
| created_at | TIMESTAMP | Auto | Creation date |
| updated_at | TIMESTAMP | Auto | Update date |

#### drivers
| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| id | UUID | PK | Unique identifier |
| employee_id | UUID | FK(employees) | Employee |
| first_name | VARCHAR(150) | Not Null | First name |
| last_name | VARCHAR(150) | Not Null | Last name |
| phone_number | VARCHAR(20) | Not Null | Phone |
| email | VARCHAR(255) | | Email |
| license_number | VARCHAR(50) | Unique, Not Null | License |
| license_type | VARCHAR(20) | Not Null | Type |
| license_expiry | DATE | Not Null | Expiry |
| years_experience | INTEGER | Default 0 | Experience |
| status | VARCHAR(20) | Default 'available' | Status |
| current_vehicle_id | UUID | FK(vehicles) | Current vehicle |
| rating | DECIMAL(3,2) | Default 5.00 | Rating |
| total_trips | INTEGER | Default 0 | Trip count |
| medical_certificate_expiry | DATE | | Medical cert |
| defensive_driving_cert | BOOLEAN | Default False | DD cert |
| notes | TEXT | | Notes |
| created_at | TIMESTAMP | Auto | Creation date |
| updated_at | TIMESTAMP | Auto | Update date |

### Audit Module

#### audit_logs
| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| id | UUID | PK | Unique identifier |
| user_id | UUID | FK(users) | User |
| user_email | VARCHAR(255) | | Email snapshot |
| user_roles | JSONB | Default [] | Roles snapshot |
| action | VARCHAR(20) | Not Null | Action |
| action_description | TEXT | | Description |
| module | VARCHAR(50) | Not Null | Module |
| resource_type | VARCHAR(100) | Not Null | Resource type |
| resource_id | VARCHAR(100) | | Resource ID |
| content_type_id | INTEGER | FK(django_content_type) | Content type |
| object_id | UUID | | Object ID |
| before_state | JSONB | | Previous state |
| after_state | JSONB | | New state |
| changes | JSONB | Default {} | Computed diff |
| ip_address | INET | | IP address |
| user_agent | TEXT | | User agent |
| request_method | VARCHAR(10) | | HTTP method |
| request_path | VARCHAR(500) | | Request path |
| request_body | JSONB | | Request body |
| success | BOOLEAN | Default True | Success |
| error_message | TEXT | | Error |
| timestamp | TIMESTAMP | Auto | Timestamp |
| duration_ms | INTEGER | | Duration |

## Relationships

### One-to-One
- `employees.user` ↔ `users.id`
- `drivers.employee` ↔ `employees.id`
- `activity_reports.activity` ↔ `activities.id`

### One-to-Many
- `departments.director` → `users.id`
- `employees.department` → `departments.id`
- `employees.supervisor` → `users.id`
- `attendance_logs.employee` → `employees.id`
- `attendance_logs.detected_office` → `offices.id`
- `payments.employee` → `employees.id`
- `payments.activity` → `activities.id`

### Many-to-Many
- `activities.staff_involved` ↔ `employees.id`
- `activity_reports.documents` ↔ `report_files.id`

## Indexes

### Performance Indexes
- `attendance_logs`: `(employee_id, date, check_type)` - Unique constraint
- `attendance_logs`: `(date, status)` - Daily attendance queries
- `attendance_summaries`: `(employee_id, date)` - Unique constraint
- `employee_reports`: `(employee_id, report_type, period_start)` - Unique constraint
- `payments`: `(status, created_at)` - Payment status queries
- `activities`: `(status, start_date)` - Active activities
- `audit_logs`: `(user_id, timestamp)` - User activity
- `audit_logs`: `(action, timestamp)` - Action queries
- `audit_logs`: `(module, timestamp)` - Module queries

### Full-Text Search
- `employees`: GIN index on `(first_name, last_name, employee_number)`
- `activities`: GIN index on `(title, description)`
- `reports`: GIN index on `(title, summary)`

## Constraints

### Unique Constraints
- `users.email`
- `users.username`
- `roles.name`
- `departments.name`
- `departments.code`
- `employees.employee_number`
- `employees.national_id`
- `offices.code`
- `vehicles.registration_number`
- `drivers.license_number`
- `activities.activity_number`
- `payments.payment_number`

### Check Constraints
- `attendance_logs.check_type IN ('check_in', 'check_out')`
- `attendance_logs.status IN ('in_office', 'out_of_office', 'remote', 'absent', 'on_leave', 'weekend', 'holiday')`
- `employees.employment_status IN ('active', 'probation', 'suspended', 'terminated', 'resigned', 'retired')`
- `payments.amount > 0`
- `activities.total_budget >= 0`
- `vehicles.radius BETWEEN 50 AND 1000`

## Triggers

### Auto-update timestamps
```sql
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = CURRENT_TIMESTAMP;
    RETURN NEW;
END;
$$ language 'plpgsql';
```

Applied to: `employees`, `activities`, `payments`, `vehicles`, `drivers`

### Audit trigger
```sql
-- Automatically creates audit log entry on UPDATE/DELETE
CREATE TRIGGER audit_trigger
AFTER UPDATE OR DELETE ON employees
FOR EACH ROW EXECUTE FUNCTION create_audit_log();
```
