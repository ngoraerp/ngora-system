"""
NGORA HR Views with Separation of Duties
"""
from rest_framework import viewsets, status, filters
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.db.models import Q
from django_filters.rest_framework import DjangoFilterBackend
from django.utils import timezone

from .models import Department, Employee, EmployeeDocument, HRActionLog, Promotion
from .serializers import (
    DepartmentSerializer, EmployeeListSerializer, EmployeeDetailSerializer,
    EmployeeCreateSerializer, EmployeeUpdateSerializer, EmployeeApprovalSerializer,
    EmployeeDocumentSerializer, HRActionLogSerializer, PromotionSerializer
)
from apps.authentication.permissions import (
    IsHRManager, IsHROfficer, IsHRStaff, IsAdmin, NoSelfApproval
)


class DepartmentViewSet(viewsets.ModelViewSet):
    """Department management"""
    queryset = Department.objects.filter(is_active=True)
    serializer_class = DepartmentSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['is_active', 'parent_department']
    search_fields = ['name', 'code', 'description']
    ordering_fields = ['name', 'created_at']

    def get_permissions(self):
        if self.action in ['create', 'update', 'partial_update', 'destroy']:
            return [IsAdmin() | IsHRManager()]
        return super().get_permissions()


class EmployeeViewSet(viewsets.ModelViewSet):
    """Employee management with SoD enforcement"""
    queryset = Employee.objects.all()
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['department', 'employment_status', 'approval_status', 'primary_office']
    search_fields = ['first_name', 'last_name', 'employee_number', 'national_id', 'job_title']
    ordering_fields = ['created_at', 'date_joined', 'last_name']

    def get_serializer_class(self):
        if self.action == 'create':
            return EmployeeCreateSerializer
        elif self.action in ['update', 'partial_update']:
            return EmployeeUpdateSerializer
        elif self.action == 'retrieve':
            return EmployeeDetailSerializer
        return EmployeeListSerializer

    def get_permissions(self):
        if self.action == 'create':
            return [IsHROfficer() | IsHRManager() | IsAdmin()]
        elif self.action in ['update', 'partial_update']:
            return [IsHROfficer() | IsHRManager() | IsAdmin()]
        elif self.action == 'destroy':
            return [IsHRManager() | IsAdmin()]
        elif self.action == 'approve':
            return [IsHRManager() | IsAdmin()]
        return [IsAuthenticated()]

    def get_queryset(self):
        user = self.request.user

        # CEO and Admin see all
        if user.is_ceo() or user.is_staff:
            return Employee.objects.all()

        # HR staff see all
        if user.is_hr_officer() or user.is_hr_manager():
            return Employee.objects.all()

        # Director sees department
        if user.is_director():
            return Employee.objects.filter(department__director=user)

        # Supervisor sees team
        if user.is_supervisor():
            return Employee.objects.filter(Q(supervisor=user) | Q(department__employees__supervisor=user)).distinct()

        # Employee sees self
        return Employee.objects.filter(user=user)

    def perform_create(self, serializer):
        serializer.save()

    def perform_update(self, serializer):
        employee = self.get_object()
        old_values = {
            'job_title': employee.job_title,
            'department': str(employee.department_id) if employee.department else None,
            'salary_grade': employee.salary_grade,
            'basic_salary': str(employee.basic_salary),
        }

        instance = serializer.save(updated_by=self.request.user)

        # Log update
        HRActionLog.objects.create(
            employee=instance,
            action_type='update',
            performed_by=self.request.user,
            old_values=old_values,
            new_values={
                'job_title': instance.job_title,
                'department': str(instance.department_id) if instance.department else None,
                'salary_grade': instance.salary_grade,
                'basic_salary': str(instance.basic_salary),
            },
            ip_address=self.request.META.get('REMOTE_ADDR')
        )

    @action(detail=True, methods=['post'], permission_classes=[IsHRManager | IsAdmin])
    def approve(self, request, pk=None):
        """HR Manager approves employee onboarding"""
        employee = self.get_object()
        serializer = EmployeeApprovalSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        action = serializer.validated_data['action']
        notes = serializer.validated_data.get('notes', '')

        if action == 'approve':
            employee.approval_status = 'approved'
            employee.approved_by = request.user
            employee.approved_at = timezone.now()

            # Create user account if not exists
            if not employee.user:
                from apps.authentication.models import User
                user = User.objects.create_user(
                    email=employee.email_personal or f"{employee.employee_number}@ngora.org",
                    username=employee.employee_number,
                    first_name=employee.first_name,
                    last_name=employee.last_name,
                    password=User.objects.make_random_password()
                )
                employee.user = user
                employee.save()

            log_action = 'approve'
            message = f"Employee {employee.get_full_name()} approved"
        elif action == 'reject':
            employee.approval_status = 'rejected'
            log_action = 'reject'
            message = f"Employee {employee.get_full_name()} rejected"
        else:
            employee.approval_status = 'draft'
            log_action = 'update'
            message = f"Changes requested for {employee.get_full_name()}"

        employee.save()

        HRActionLog.objects.create(
            employee=employee,
            action_type=log_action,
            performed_by=request.user,
            new_values={'approval_status': employee.approval_status, 'notes': notes},
            notes=notes,
            ip_address=request.META.get('REMOTE_ADDR')
        )

        return Response({'message': message, 'status': employee.approval_status})

    @action(detail=True, methods=['post'], permission_classes=[IsHRManager | IsAdmin])
    def terminate(self, request, pk=None):
        """Terminate employee"""
        employee = self.get_object()
        employee.employment_status = 'terminated'
        employee.save()

        if employee.user:
            employee.user.is_active = False
            employee.user.save()

        HRActionLog.objects.create(
            employee=employee,
            action_type='terminate',
            performed_by=request.user,
            old_values={'employment_status': 'active'},
            new_values={'employment_status': 'terminated'},
            ip_address=request.META.get('REMOTE_ADDR')
        )

        return Response({'message': f'Employee {employee.get_full_name()} terminated'})

    @action(detail=True, methods=['post'], permission_classes=[IsHROfficer | IsHRManager])
    def upload_document(self, request, pk=None):
        """Upload employee document"""
        employee = self.get_object()

        files = request.FILES.getlist('files')
        doc_type = request.data.get('document_type', 'other')

        documents = []
        for file in files:
            doc = EmployeeDocument.objects.create(
                employee=employee,
                document_type=doc_type,
                title=file.name,
                file=file,
                uploaded_by=request.user
            )
            documents.append(EmployeeDocumentSerializer(doc, context={'request': request}).data)

        HRActionLog.objects.create(
            employee=employee,
            action_type='document_upload',
            performed_by=request.user,
            new_values={'documents_uploaded': len(files)},
            ip_address=request.META.get('REMOTE_ADDR')
        )

        return Response({'documents': documents, 'count': len(documents)})

    @action(detail=False, methods=['get'])
    def pending_approvals(self, request):
        """Get employees pending approval (HR Manager dashboard)"""
        if not (request.user.is_hr_manager() or request.user.is_staff):
            return Response({'error': 'Permission denied'}, status=status.HTTP_403_FORBIDDEN)

        pending = Employee.objects.filter(approval_status__in=['draft', 'pending_hr', 'pending_manager'])
        serializer = EmployeeListSerializer(pending, many=True)
        return Response(serializer.data)

    @action(detail=False, methods=['get'])
    def statistics(self, request):
        """HR statistics"""
        from django.db.models import Count

        stats = {
            'total_employees': Employee.objects.count(),
            'active_employees': Employee.objects.filter(employment_status='active').count(),
            'pending_approvals': Employee.objects.filter(approval_status='draft').count(),
            'by_department': list(Employee.objects.values('department__name').annotate(count=Count('id')).order_by('-count')),
            'by_status': list(Employee.objects.values('employment_status').annotate(count=Count('id'))),
        }
        return Response(stats)


class EmployeeDocumentViewSet(viewsets.ModelViewSet):
    """Employee document management"""
    queryset = EmployeeDocument.objects.all()
    serializer_class = EmployeeDocumentSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        if user.is_hr_officer() or user.is_hr_manager() or user.is_staff:
            return EmployeeDocument.objects.all()
        # Employee sees own documents
        try:
            employee = user.employee_profile
            return EmployeeDocument.objects.filter(employee=employee)
        except:
            return EmployeeDocument.objects.none()


class HRActionLogViewSet(viewsets.ReadOnlyModelViewSet):
    """HR audit log - read only"""
    queryset = HRActionLog.objects.all()
    serializer_class = HRActionLogSerializer
    permission_classes = [IsHRManager | IsAdmin]
    filter_backends = [DjangoFilterBackend, filters.OrderingFilter]
    filterset_fields = ['employee', 'action_type', 'performed_by']
    ordering_fields = ['performed_at']


class PromotionViewSet(viewsets.ModelViewSet):
    """Employee promotion management"""
    queryset = Promotion.objects.all()
    serializer_class = PromotionSerializer
    permission_classes = [IsAuthenticated]

    def get_permissions(self):
        if self.action in ['create', 'update', 'partial_update']:
            return [IsHROfficer() | IsHRManager()]
        elif self.action == 'approve':
            return [IsHRManager()]
        return super().get_permissions()

    @action(detail=True, methods=['post'], permission_classes=[IsHRManager])
    def approve(self, request, pk=None):
        promotion = self.get_object()
        promotion.status = 'approved'
        promotion.approved_by = request.user
        promotion.approved_at = timezone.now()
        promotion.save()

        # Update employee
        employee = promotion.employee
        employee.job_title = promotion.to_job_title
        employee.salary_grade = promotion.to_salary_grade
        if promotion.to_department:
            employee.department = promotion.to_department
        employee.save()

        return Response({'message': 'Promotion approved', 'promotion': PromotionSerializer(promotion).data})
