# NGORA System API Documentation

## Base URL
```
https://api.ngora.org/api/
```

## Authentication
All API requests require a valid JWT token in the Authorization header:
```
Authorization: Bearer <access_token>
```

### Authentication Endpoints

#### POST /api/auth/login/
Login with email and password.
```json
{
  "email": "user@ngora.org",
  "password": "secure_password",
  "device_info": "Chrome on Windows"
}
```

Response:
```json
{
  "access": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9...",
  "refresh": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9...",
  "user": {
    "id": "uuid",
    "email": "user@ngora.org",
    "first_name": "John",
    "last_name": "Doe",
    "roles": [...]
  },
  "session_id": "uuid"
}
```

#### POST /api/auth/logout/
Logout and invalidate the refresh token.
```json
{
  "refresh": "refresh_token_here"
}
```

#### POST /api/auth/password/change/
Change password (requires current password).
```json
{
  "current_password": "old_password",
  "new_password": "new_password",
  "confirm_password": "new_password"
}
```

#### POST /api/auth/password/reset-request/
Request password reset OTP.
```json
{
  "email": "user@ngora.org"
}
```

#### POST /api/auth/password/reset-confirm/
Confirm password reset with OTP.
```json
{
  "email": "user@ngora.org",
  "token": "123456",
  "new_password": "new_password"
}
```

## HR Module

### Employees

#### GET /api/hr/employees/
List all employees (role-based filtering applied).

Query Parameters:
- `department`: Filter by department UUID
- `employment_status`: active, probation, suspended, terminated, etc.
- `approval_status`: draft, pending_hr, approved, rejected
- `primary_office`: Filter by office UUID
- `search`: Search by name, employee number, or national ID

#### POST /api/hr/employees/
Create new employee (HR Officer only).
```json
{
  "employee_number": "EMP001",
  "first_name": "John",
  "last_name": "Doe",
  "date_of_birth": "1990-01-01",
  "gender": "male",
  "national_id": "1234567890123",
  "phone_primary": "+250788123456",
  "address": "Kigali, Rwanda",
  "emergency_contact_name": "Jane Doe",
  "emergency_contact_phone": "+250788654321",
  "emergency_contact_relation": "Spouse",
  "department": "uuid",
  "job_title": "Software Developer",
  "employment_type": "full_time",
  "date_joined": "2024-01-01",
  "salary_grade": "Grade 5",
  "basic_salary": "500000.00",
  "bank_name": "Bank of Kigali",
  "bank_account": "1234567890",
  "primary_office": "uuid"
}
```

#### GET /api/hr/employees/{id}/
Get employee details.

#### PATCH /api/hr/employees/{id}/
Update employee (HR Officer or Manager).

#### POST /api/hr/employees/{id}/approve/
Approve or reject employee (HR Manager only).
```json
{
  "action": "approve",
  "notes": "Approved for onboarding"
}
```

#### POST /api/hr/employees/{id}/terminate/
Terminate employee (HR Manager only).

#### POST /api/hr/employees/{id}/upload_document/
Upload employee document.
```multipart/form-data
files[]: [file1, file2]
document_type: "national_id"
```

### Departments

#### GET /api/hr/departments/
List all departments.

#### POST /api/hr/departments/
Create department (Admin only).
```json
{
  "name": "IT Department",
  "code": "IT",
  "description": "Information Technology",
  "director": "user_uuid"
}
```

## Attendance Module

### Offices

#### GET /api/attendance/offices/
List all offices with GPS coordinates.

#### POST /api/attendance/offices/
Create office with geo-fencing.
```json
{
  "name": "Main Office",
  "code": "HQ001",
  "address": "KN 5 Rd, Kigali",
  "district": "Nyarugenge",
  "region": "Kigali City",
  "location": {
    "type": "Point",
    "coordinates": [30.0619, -1.9441]
  },
  "radius": 200,
  "operating_hours_start": "08:00",
  "operating_hours_end": "17:00"
}
```

#### GET /api/attendance/offices/nearby/
Find offices near coordinates.
Query Parameters:
- `lat`: Latitude
- `lon`: Longitude
- `radius`: Search radius in meters (default: 5000)

### Attendance Logs

#### POST /api/attendance/logs/check_in/
Check in with GPS coordinates.
```json
{
  "latitude": -1.9441,
  "longitude": 30.0619,
  "accuracy": 10.5,
  "altitude": 1500.0,
  "device_type": "web",
  "notes": "Working from office"
}
```

Response:
```json
{
  "message": "Check-in successful",
  "attendance": {...},
  "status": "in_office",
  "is_valid": true,
  "distance": 45.2,
  "is_late": false,
  "late_minutes": 0
}
```

#### POST /api/attendance/logs/check_out/
Check out with GPS coordinates.

#### GET /api/attendance/logs/my_attendance/
Get current user's attendance history.
Query Parameters:
- `start_date`: Start date (YYYY-MM-DD)
- `end_date`: End date (YYYY-MM-DD)

#### GET /api/attendance/logs/team_attendance/
Get team attendance (Supervisor only).
Query Parameters:
- `date`: Date to check (YYYY-MM-DD)

### Leave Requests

#### GET /api/attendance/leave/
List leave requests.

#### POST /api/attendance/leave/
Create leave request.
```json
{
  "leave_type": "annual",
  "start_date": "2024-03-01",
  "end_date": "2024-03-05",
  "reason": "Family vacation",
  "supporting_document": [file]
}
```

#### POST /api/attendance/leave/{id}/supervisor_approve/
Supervisor approval.
```json
{
  "action": "approve",
  "notes": "Approved"
}
```

#### POST /api/attendance/leave/{id}/hr_approve/
HR Manager final approval.

## Reports Module

#### GET /api/reports/reports/
List reports (role-based access).

#### POST /api/reports/reports/
Create report.
```json
{
  "report_type": "weekly",
  "title": "Weekly Report - Week 10",
  "summary": "Summary of activities",
  "period_start": "2024-03-04",
  "period_end": "2024-03-08",
  "tasks_completed": "1. Completed project X
2. Attended meeting Y",
  "challenges": "Resource constraints",
  "achievements": "Delivered milestone on time",
  "next_week_plan": "Start phase 2",
  "hours_worked": 40,
  "tasks_count": 5,
  "meetings_attended": 3
}
```

#### POST /api/reports/reports/{id}/submit/
Submit report for review.

#### POST /api/reports/reports/{id}/review/
Review report (Supervisor/Director/CEO).
```json
{
  "action": "approve",
  "comments": "Good work",
  "rating": 4
}
```

## Activities Module

#### GET /api/activities/activities/
List activities.

#### POST /api/activities/activities/
Create activity.
```json
{
  "title": "Community Outreach Program",
  "description": "Health screening in rural areas",
  "purpose": "Provide healthcare services",
  "location": "Bugesera District",
  "location_coordinates": "-2.1234,30.5678",
  "start_date": "2024-04-01",
  "end_date": "2024-04-05",
  "priority": "high",
  "activity_type": "community",
  "total_budget": "5000000.00",
  "requires_transport": true,
  "staff_ids": ["uuid1", "uuid2"],
  "budget_items": [
    {
      "item_name": "Transport",
      "category": "transport",
      "quantity": 5,
      "unit_cost": "200000.00"
    }
  ]
}
```

#### POST /api/activities/activities/{id}/submit/
Submit activity for approval.

#### POST /api/activities/activities/{id}/approve/
Approve activity at appropriate level.
```json
{
  "action": "approve",
  "comments": "Approved for execution",
  "budget_approved": "4500000.00"
}
```

#### POST /api/activities/activities/{id}/start_execution/
Start execution (after CEO approval).

#### POST /api/activities/activities/{id}/add_progress/
Add progress update.
```json
{
  "update_text": "Completed phase 1",
  "progress_percentage": 50,
  "expenses_incurred": "1500000.00",
  "photos": ["url1", "url2"]
}
```

#### POST /api/activities/activities/{id}/complete/
Mark as completed.

#### POST /api/activities/activities/{id}/submit_report/
Submit post-activity report.
```json
{
  "summary": "Successfully completed outreach",
  "objectives_achieved": "Screened 500 patients",
  "actual_expenses": "4800000.00",
  "beneficiaries_reached": 500,
  "success_rating": 5
}
```

## Finance Module

### Payments

#### GET /api/finance/payments/
List payments.

#### POST /api/finance/payments/
Create payment request.
```json
{
  "payment_type": "vendor",
  "title": "Office Supplies Payment",
  "description": "Payment for Q1 office supplies",
  "amount": "2500000.00",
  "currency": "RWF",
  "vendor_name": "Office Solutions Ltd",
  "bank_name": "Bank of Kigali",
  "bank_account": "1234567890"
}
```

#### POST /api/finance/payments/{id}/submit/
Submit payment for approval.

#### POST /api/finance/payments/{id}/approve/
Approve payment (Finance/Director/CEO).
```json
{
  "action": "approve",
  "comments": "Approved"
}
```

#### POST /api/finance/payments/{id}/process/
Process approved payment.
```json
{
  "transaction_reference": "TXN123456"
}
```

#### POST /api/finance/payments/{id}/upload_proof/
Upload proof of payment.
```multipart/form-data
proof: [file]
```

#### POST /api/finance/payments/{id}/verify/
Verify completed payment.

### Budget

#### GET /api/finance/budget-periods/
List budget periods.

#### POST /api/finance/budget-periods/
Create budget period.
```json
{
  "name": "FY 2024",
  "start_date": "2024-01-01",
  "end_date": "2024-12-31",
  "total_budget": "1000000000.00"
}
```

#### GET /api/finance/department-budgets/
List department budgets.

#### GET /api/finance/department-budgets/utilization/
Budget utilization report.

## Vehicles Module

#### GET /api/vehicles/vehicles/
List vehicles.

#### POST /api/vehicles/vehicles/
Create vehicle.
```json
{
  "registration_number": "RA123ABC",
  "make": "Toyota",
  "model": "Land Cruiser",
  "year": 2022,
  "vehicle_type": "suv",
  "category": "field",
  "fuel_type": "diesel",
  "seating_capacity": 7,
  "insurance_expiry": "2025-01-01",
  "inspection_date": "2024-01-01",
  "next_service_due": "2024-06-01"
}
```

#### GET /api/vehicles/vehicles/available/
List available vehicles.

#### GET /api/vehicles/vehicles/needing_maintenance/
List vehicles needing maintenance.

#### POST /api/vehicles/vehicles/auto_assign/
Auto-assign vehicle and driver to activity.
```json
{
  "activity_id": "uuid",
  "required_capacity": 5,
  "vehicle_category": "field",
  "preferred_fuel_type": "diesel",
  "start_time": "2024-04-01T08:00:00Z",
  "end_time": "2024-04-05T17:00:00Z",
  "location": "Bugesera District"
}
```

### Drivers

#### GET /api/vehicles/drivers/
List drivers.

#### POST /api/vehicles/drivers/
Create driver.
```json
{
  "first_name": "Jean",
  "last_name": "Mugabo",
  "phone_number": "+250788123456",
  "license_number": "DL123456",
  "license_type": "c",
  "license_expiry": "2025-01-01",
  "years_experience": 10
}
```

## Dashboard

#### GET /api/dashboard/employee/
Employee dashboard data.

#### GET /api/dashboard/supervisor/
Supervisor dashboard data.

#### GET /api/dashboard/director/
Director dashboard data.

#### GET /api/dashboard/ceo/
CEO dashboard data.

#### GET /api/dashboard/hr/
HR dashboard data.

#### GET /api/dashboard/finance/
Finance dashboard data.

#### GET /api/dashboard/health/
System health check.

## Error Responses

All errors follow this format:
```json
{
  "error": "Error description",
  "detail": "Detailed error message",
  "code": "error_code"
}
```

Common HTTP Status Codes:
- `200` - Success
- `201` - Created
- `400` - Bad Request
- `401` - Unauthorized (invalid/expired token)
- `403` - Forbidden (insufficient permissions)
- `404` - Not Found
- `422` - Validation Error
- `500` - Internal Server Error

## Rate Limiting
- Anonymous: 100 requests/day
- Authenticated: 1000 requests/day
- Attendance endpoints: 50 requests/hour

## Pagination
All list endpoints support pagination:
- `page`: Page number (default: 1)
- `page_size`: Items per page (default: 20, max: 100)

Response includes:
```json
{
  "count": 100,
  "next": "https://api.ngora.org/api/hr/employees/?page=2",
  "previous": null,
  "results": [...]
}
```
