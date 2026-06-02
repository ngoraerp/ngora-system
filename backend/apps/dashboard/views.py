"""
NGORA Dashboard Views
Role-based dashboards with KPIs and analytics
"""
from rest_framework import viewsets, status
from rest_framework.decorators import api_view, permission_classes, action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from django.db.models import Count, Sum, Avg, Q
from django.utils import timezone
from datetime import date, timedelta

from apps.hr.models import Employee
from apps.attendance.models import AttendanceLog, AttendanceSummary, LeaveRequest
from apps.reports.models import EmployeeReport
from apps.activities.models import Activity
from apps.finance.models import Payment, ExpenseClaim, DepartmentBudget
from apps.vehicles.models import Vehicle, Driver, MaintenanceRecord
from apps.notifications.models import Notification


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def employee_dashboard(request):
    """Employee Dashboard"""
    user = request.user

    try:
        employee = user.employee_profile
    except Employee.DoesNotExist:
        return Response({'error': 'Employee profile not found'}, status=status.HTTP_404_NOT_FOUND)

    today = date.today()
    week_start = today - timedelta(days=today.weekday())
    month_start = today.replace(day=1)

    # Attendance
    today_attendance = AttendanceLog.objects.filter(employee=employee, date=today).first()
    week_attendance = AttendanceSummary.objects.filter(
        employee=employee,
        date__range=[week_start, today]
    ).aggregate(
        present_days=Count('id', filter=Q(is_present=True)),
        late_days=Count('id', filter=Q(is_late=True)),
        total_hours=Sum('hours_worked')
    )

    # Reports
    pending_reports = EmployeeReport.objects.filter(
        employee=employee,
        status__in=['draft', 'submitted', 'supervisor_rejected', 'director_rejected', 'ceo_rejected']
    ).count()

    # Activities
    my_activities = Activity.objects.filter(
        staff_involved=employee,
        status__in=['approved', 'execution']
    ).count()

    # Leave
    leave_balance = LeaveRequest.objects.filter(
        employee=employee,
        status='hr_approved',
        start_date__year=today.year
    ).aggregate(total_days=Sum('days_requested'))['total_days'] or 0

    # Notifications
    unread_notifications = Notification.objects.filter(user=user, is_read=False).count()

    data = {
        'attendance': {
            'today_status': today_attendance.status if today_attendance else 'absent',
            'week_present': week_attendance['present_days'] or 0,
            'week_late': week_attendance['late_days'] or 0,
            'week_hours': float(week_attendance['total_hours'] or 0),
        },
        'reports': {
            'pending': pending_reports,
            'submitted_this_month': EmployeeReport.objects.filter(
                employee=employee,
                created_at__month=today.month
            ).count(),
        },
        'activities': {
            'active': my_activities,
            'completed_this_month': Activity.objects.filter(
                staff_involved=employee,
                status='completed',
                actual_end_date__month=today.month
            ).count(),
        },
        'leave': {
            'used_this_year': leave_balance,
            'pending_requests': LeaveRequest.objects.filter(
                employee=employee,
                status='pending'
            ).count(),
        },
        'notifications': {
            'unread': unread_notifications,
            'total': Notification.objects.filter(user=user).count(),
        },
    }

    return Response(data)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def supervisor_dashboard(request):
    """Supervisor/Manager Dashboard"""
    user = request.user

    if not user.is_supervisor():
        return Response({'error': 'Supervisor access required'}, status=status.HTTP_403_FORBIDDEN)

    today = date.today()
    week_start = today - timedelta(days=today.weekday())

    # Team stats
    team = Employee.objects.filter(supervisor=user)
    team_count = team.count()

    # Attendance
    team_attendance_today = AttendanceLog.objects.filter(
        employee__supervisor=user,
        date=today,
        check_type='check_in'
    ).count()

    team_attendance_week = AttendanceSummary.objects.filter(
        employee__supervisor=user,
        date__range=[week_start, today]
    ).aggregate(
        present_days=Count('id', filter=Q(is_present=True)),
        late_days=Count('id', filter=Q(is_late=True)),
    )

    # Pending approvals
    pending_reports = EmployeeReport.objects.filter(
        supervisor=user,
        status='submitted'
    ).count()

    pending_activities = Activity.objects.filter(
        supervisor=user,
        status='supervisor_review'
    ).count()

    pending_leave = LeaveRequest.objects.filter(
        supervisor=user,
        status='pending'
    ).count()

    # Team activities
    team_activities = Activity.objects.filter(
        staff_involved__supervisor=user,
        status='execution'
    ).count()

    data = {
        'team': {
            'total_members': team_count,
            'active_today': team_attendance_today,
            'attendance_rate': round(team_attendance_today / team_count * 100, 1) if team_count else 0,
        },
        'attendance': {
            'week_present': team_attendance_week['present_days'] or 0,
            'week_late': team_attendance_week['late_days'] or 0,
        },
        'approvals': {
            'pending_reports': pending_reports,
            'pending_activities': pending_activities,
            'pending_leave': pending_leave,
            'total_pending': pending_reports + pending_activities + pending_leave,
        },
        'activities': {
            'in_execution': team_activities,
            'completed_this_month': Activity.objects.filter(
                staff_involved__supervisor=user,
                status='completed',
                actual_end_date__month=today.month
            ).count(),
        },
    }

    return Response(data)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def director_dashboard(request):
    """Director Dashboard"""
    user = request.user

    if not user.is_director():
        return Response({'error': 'Director access required'}, status=status.HTTP_403_FORBIDDEN)

    today = date.today()
    month_start = today.replace(day=1)

    # Department stats
    from apps.hr.models import Department
    department = Department.objects.filter(director=user).first()

    if not department:
        return Response({'error': 'No department assigned'}, status=status.HTTP_404_NOT_FOUND)

    dept_employees = Employee.objects.filter(department=department)

    # Financial
    dept_budget = DepartmentBudget.objects.filter(
        department=department,
        budget_period__is_active=True
    ).first()

    # Activities
    dept_activities = Activity.objects.filter(
        staff_involved__department=department
    )

    # Reports
    dept_reports = EmployeeReport.objects.filter(
        employee__department=department
    )

    data = {
        'department': {
            'name': department.name,
            'employee_count': dept_employees.count(),
            'active_employees': dept_employees.filter(employment_status='active').count(),
        },
        'budget': {
            'allocated': str(dept_budget.allocated_amount) if dept_budget else '0',
            'spent': str(dept_budget.spent_amount) if dept_budget else '0',
            'remaining': str(dept_budget.remaining_amount) if dept_budget else '0',
            'utilization': round(dept_budget.spent_amount / dept_budget.allocated_amount * 100, 1) if dept_budget and dept_budget.allocated_amount else 0,
        },
        'activities': {
            'total': dept_activities.count(),
            'in_execution': dept_activities.filter(status='execution').count(),
            'completed_this_month': dept_activities.filter(status='completed', actual_end_date__month=today.month).count(),
            'pending_approval': dept_activities.filter(status='director_review').count(),
        },
        'reports': {
            'total_this_month': dept_reports.filter(created_at__month=today.month).count(),
            'pending_review': dept_reports.filter(status='supervisor_review', employee__department=department).count(),
        },
        'attendance': {
            'present_today': AttendanceLog.objects.filter(
                employee__department=department,
                date=today,
                status='in_office'
            ).count(),
            'attendance_rate': round(
                AttendanceLog.objects.filter(
                    employee__department=department,
                    date=today,
                    status='in_office'
                ).count() / max(dept_employees.filter(employment_status='active').count(), 1) * 100, 1
            ),
        },
    }

    return Response(data)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def ceo_dashboard(request):
    """CEO Dashboard - Full system visibility"""
    user = request.user

    if not user.is_ceo():
        return Response({'error': 'CEO access required'}, status=status.HTTP_403_FORBIDDEN)

    today = date.today()
    month_start = today.replace(day=1)
    year_start = today.replace(month=1, day=1)

    # Organization-wide stats
    total_employees = Employee.objects.count()
    active_employees = Employee.objects.filter(employment_status='active').count()

    # Attendance
    today_attendance = AttendanceLog.objects.filter(date=today, check_type='check_in')
    attendance_stats = {
        'total_checkins': today_attendance.count(),
        'in_office': today_attendance.filter(status='in_office').count(),
        'out_of_office': today_attendance.filter(status='out_of_office').count(),
        'remote': today_attendance.filter(status='remote').count(),
        'absent': active_employees - today_attendance.count(),
    }

    # Financial
    payments_this_month = Payment.objects.filter(
        created_at__month=today.month,
        status__in=['approved', 'processing', 'completed']
    )

    total_budget = DepartmentBudget.objects.filter(
        budget_period__is_active=True
    ).aggregate(total=Sum('allocated_amount'))['total'] or 0

    total_spent = DepartmentBudget.objects.filter(
        budget_period__is_active=True
    ).aggregate(total=Sum('spent_amount'))['total'] or 0

    # Activities
    activities_stats = {
        'total': Activity.objects.count(),
        'in_execution': Activity.objects.filter(status='execution').count(),
        'completed_this_month': Activity.objects.filter(
            status='completed',
            actual_end_date__month=today.month
        ).count(),
        'pending_approval': Activity.objects.filter(
            status__in=['supervisor_review', 'finance_review', 'director_review', 'ceo_approval']
        ).count(),
    }

    # Reports
    reports_stats = {
        'total_this_month': EmployeeReport.objects.filter(created_at__month=today.month).count(),
        'pending_review': EmployeeReport.objects.filter(
            status__in=['submitted', 'supervisor_review', 'director_review']
        ).count(),
        'approved': EmployeeReport.objects.filter(status='approved').count(),
    }

    # Vehicles
    vehicle_stats = {
        'total': Vehicle.objects.count(),
        'available': Vehicle.objects.filter(status='available').count(),
        'in_use': Vehicle.objects.filter(status='in_use').count(),
        'maintenance': Vehicle.objects.filter(status='maintenance').count(),
        'needing_maintenance': Vehicle.objects.filter(next_service_due__lte=today).count(),
    }

    # Pending approvals by level
    pending_approvals = {
        'supervisor': Activity.objects.filter(status='supervisor_review').count() + 
                     EmployeeReport.objects.filter(status='submitted').count(),
        'finance': Activity.objects.filter(status='finance_review').count() +
                   Payment.objects.filter(status='finance_review').count(),
        'director': Activity.objects.filter(status='director_review').count() +
                    Payment.objects.filter(status='director_approval').count(),
        'ceo': Activity.objects.filter(status='ceo_approval').count() +
               Payment.objects.filter(status='ceo_approval').count(),
    }

    data = {
        'organization': {
            'total_employees': total_employees,
            'active_employees': active_employees,
            'departments': Employee.objects.values('department__name').annotate(count=Count('id')).count(),
        },
        'attendance': attendance_stats,
        'financial': {
            'total_budget': str(total_budget),
            'total_spent': str(total_spent),
            'remaining': str(total_budget - total_spent),
            'utilization': round(total_spent / total_budget * 100, 1) if total_budget else 0,
            'payments_this_month': str(payments_this_month.aggregate(total=Sum('amount'))['total'] or 0),
            'pending_payments': Payment.objects.filter(
                status__in=['pending', 'finance_review', 'director_approval', 'ceo_approval']
            ).count(),
        },
        'activities': activities_stats,
        'reports': reports_stats,
        'vehicles': vehicle_stats,
        'pending_approvals': pending_approvals,
        'alerts': {
            'insurance_expiring': Vehicle.objects.filter(insurance_expiry__lte=today + timedelta(days=30)).count(),
            'license_expiring': Driver.objects.filter(license_expiry__lte=today + timedelta(days=30)).count(),
            'pending_hr_approvals': Employee.objects.filter(approval_status='draft').count(),
        },
    }

    return Response(data)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def hr_dashboard(request):
    """HR Dashboard"""
    user = request.user

    if not (user.is_hr_officer() or user.is_hr_manager()):
        return Response({'error': 'HR access required'}, status=status.HTTP_403_FORBIDDEN)

    today = date.today()
    month_start = today.replace(day=1)

    data = {
        'employees': {
            'total': Employee.objects.count(),
            'active': Employee.objects.filter(employment_status='active').count(),
            'on_probation': Employee.objects.filter(employment_status='probation').count(),
            'pending_approval': Employee.objects.filter(approval_status='draft').count(),
            'new_this_month': Employee.objects.filter(created_at__month=today.month).count(),
        },
        'attendance': {
            'present_today': AttendanceLog.objects.filter(date=today, status='in_office').count(),
            'late_today': AttendanceSummary.objects.filter(date=today, is_late=True).count(),
            'on_leave': LeaveRequest.objects.filter(
                status='hr_approved',
                start_date__lte=today,
                end_date__gte=today
            ).count(),
        },
        'leave': {
            'pending_requests': LeaveRequest.objects.filter(status='pending').count(),
            'approved_this_month': LeaveRequest.objects.filter(
                status='hr_approved',
                hr_approved_at__month=today.month
            ).count(),
        },
        'documents': {
            'total_documents': EmployeeDocument.objects.count(),
            'uploaded_this_month': EmployeeDocument.objects.filter(uploaded_at__month=today.month).count(),
        },
    }

    return Response(data)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def finance_dashboard(request):
    """Finance Manager Dashboard"""
    user = request.user

    if not user.is_finance_manager():
        return Response({'error': 'Finance Manager access required'}, status=status.HTTP_403_FORBIDDEN)

    today = date.today()
    month_start = today.replace(day=1)

    # Budget overview
    active_budgets = DepartmentBudget.objects.filter(budget_period__is_active=True)

    # Payments
    payments_stats = {
        'total_this_month': Payment.objects.filter(created_at__month=today.month).count(),
        'pending_approval': Payment.objects.filter(status='finance_review').count(),
        'approved_pending_processing': Payment.objects.filter(status='approved').count(),
        'processing': Payment.objects.filter(status='processing').count(),
        'completed': Payment.objects.filter(status='completed', processed_at__month=today.month).count(),
        'total_amount_this_month': str(Payment.objects.filter(
            created_at__month=today.month,
            status__in=['approved', 'processing', 'completed']
        ).aggregate(total=Sum('amount'))['total'] or 0),
    }

    # Expense claims
    expense_stats = {
        'pending': ExpenseClaim.objects.filter(status='pending').count(),
        'pending_finance': ExpenseClaim.objects.filter(status='supervisor_approved').count(),
        'approved_this_month': ExpenseClaim.objects.filter(
            status='approved',
            finance_approved_at__month=today.month
        ).count(),
    }

    # Activities requiring budget
    budget_activities = Activity.objects.filter(
        status__in=['finance_review', 'director_review', 'ceo_approval', 'approved']
    ).aggregate(
        total_budget=Sum('total_budget'),
        count=Count('id')
    )

    data = {
        'budget': {
            'total_allocated': str(active_budgets.aggregate(total=Sum('allocated_amount'))['total'] or 0),
            'total_spent': str(active_budgets.aggregate(total=Sum('spent_amount'))['total'] or 0),
            'total_remaining': str(active_budgets.aggregate(total=Sum('remaining_amount'))['total'] or 0),
            'by_department': list(active_budgets.values(
                'department__name'
            ).annotate(
                allocated=Sum('allocated_amount'),
                spent=Sum('spent_amount'),
                remaining=Sum('remaining_amount')
            )),
        },
        'payments': payments_stats,
        'expenses': expense_stats,
        'activities': {
            'pending_budget_approval': Activity.objects.filter(status='finance_review').count(),
            'total_budget_pending': str(budget_activities['total_budget'] or 0),
            'count': budget_activities['count'] or 0,
        },
    }

    return Response(data)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def system_health(request):
    """System health check"""
    from django.db import connection

    # Check database
    db_status = 'healthy'
    try:
        with connection.cursor() as cursor:
            cursor.execute("SELECT 1")
    except Exception as e:
        db_status = f'unhealthy: {str(e)}'

    # Check storage
    import shutil
    total, used, free = shutil.disk_usage('/')
    storage_status = {
        'total_gb': round(total / (2**30), 2),
        'used_gb': round(used / (2**30), 2),
        'free_gb': round(free / (2**30), 2),
        'usage_percent': round(used / total * 100, 1),
    }

    data = {
        'status': 'healthy' if db_status == 'healthy' else 'degraded',
        'database': db_status,
        'storage': storage_status,
        'timestamp': timezone.now().isoformat(),
    }

    return Response(data)
