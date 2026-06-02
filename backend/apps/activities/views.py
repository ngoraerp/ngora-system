"""
NGORA Activities Views with Full Approval Workflow
"""
from rest_framework import viewsets, status, filters
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from django.db.models import Q, Count, Sum
from django_filters.rest_framework import DjangoFilterBackend
from django.utils import timezone
from datetime import date

from .models import Activity, ActivityApproval, ActivityStaff, ActivityBudget, ActivityReport, ActivityProgressUpdate
from .serializers import (
    ActivityListSerializer, ActivityDetailSerializer, ActivityCreateSerializer,
    ActivityApprovalSerializer, ActivityApprovalActionSerializer,
    ActivityStaffSerializer, ActivityBudgetSerializer,
    ActivityProgressUpdateSerializer, ActivityProgressUpdateCreateSerializer,
    ActivityReportSerializer, ActivityReportCreateSerializer
)
from apps.authentication.permissions import (
    IsSupervisor, IsFinanceManager, IsDirector, IsCEO, IsAdmin
)
from apps.hr.models import Employee
from apps.notifications.utils import create_notification


class ActivityViewSet(viewsets.ModelViewSet):
    """Activity management with full approval workflow"""
    queryset = Activity.objects.all()
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['status', 'priority', 'activity_type', 'start_date', 'supervisor']
    search_fields = ['title', 'description', 'activity_number', 'location']
    ordering_fields = ['created_at', 'start_date', 'priority', 'total_budget']

    def get_serializer_class(self):
        if self.action == 'create':
            return ActivityCreateSerializer
        elif self.action == 'retrieve':
            return ActivityDetailSerializer
        return ActivityListSerializer

    def get_permissions(self):
        if self.action == 'create':
            return [IsAuthenticated()]
        elif self.action in ['update', 'partial_update', 'destroy']:
            return [IsAuthenticated()]
        elif self.action == 'approve':
            return [IsSupervisor() | IsFinanceManager() | IsDirector() | IsCEO()]
        elif self.action == 'start_execution':
            return [IsSupervisor() | IsAdmin()]
        elif self.action == 'complete':
            return [IsSupervisor() | IsAdmin()]
        return [IsAuthenticated()]

    def get_queryset(self):
        user = self.request.user

        if user.is_ceo() or user.is_staff:
            return Activity.objects.all()
        elif user.is_director():
            return Activity.objects.filter(
                Q(director=user) |
                Q(status__in=['director_review', 'ceo_approval', 'approved', 'execution', 'completed'])
            )
        elif user.is_finance_manager():
            return Activity.objects.filter(
                Q(finance_manager=user) |
                Q(status__in=['finance_review', 'director_review', 'ceo_approval', 'approved', 'execution', 'completed'])
            )
        elif user.is_supervisor():
            return Activity.objects.filter(
                Q(supervisor=user) |
                Q(created_by=user) |
                Q(status__in=['supervisor_review', 'finance_review', 'approved', 'execution', 'completed'])
            )
        elif hasattr(user, 'employee_profile'):
            return Activity.objects.filter(staff_involved=user.employee_profile)

        return Activity.objects.filter(created_by=user)

    def perform_create(self, serializer):
        # Generate activity number
        import uuid
        activity_num = f"ACT-{timezone.now().year}-{uuid.uuid4().hex[:8].upper()}"

        activity = serializer.save(
            created_by=self.request.user,
            activity_number=activity_num,
            status='draft'
        )

        # Add staff
        staff_ids = self.request.data.get('staff_ids', [])
        for staff_id in staff_ids:
            try:
                emp = Employee.objects.get(id=staff_id)
                ActivityStaff.objects.create(activity=activity, employee=emp)
            except Employee.DoesNotExist:
                pass

        # Add budget items
        budget_items = self.request.data.get('budget_items', [])
        for item in budget_items:
            ActivityBudget.objects.create(activity=activity, **item)

        # Set supervisor
        if hasattr(self.request.user, 'employee_profile') and self.request.user.employee_profile.supervisor:
            activity.supervisor = self.request.user.employee_profile.supervisor
            activity.save()

    @action(detail=True, methods=['post'])
    def submit(self, request, pk=None):
        """Submit activity for approval"""
        activity = self.get_object()

        if activity.created_by != request.user and not request.user.is_staff:
            return Response({'error': 'Only creator can submit'}, status=status.HTTP_403_FORBIDDEN)

        if not activity.is_editable:
            return Response({'error': 'Activity cannot be submitted'}, status=status.HTTP_400_BAD_REQUEST)

        if not activity.supervisor:
            if hasattr(request.user, 'employee_profile') and request.user.employee_profile.supervisor:
                activity.supervisor = request.user.employee_profile.supervisor
            else:
                return Response({'error': 'No supervisor assigned'}, status=status.HTTP_400_BAD_REQUEST)

        activity.status = 'supervisor_review'
        activity.save()

        # Notify supervisor
        create_notification(
            user=activity.supervisor,
            title="Activity Pending Review",
            message=f"{activity.title} requires your approval",
            notification_type='activity_approval',
            related_object=activity
        )

        return Response({
            'message': 'Activity submitted for approval',
            'activity': ActivityDetailSerializer(activity, context={'request': request}).data
        })

    @action(detail=True, methods=['post'], permission_classes=[IsSupervisor | IsFinanceManager | IsDirector | IsCEO])
    def approve(self, request, pk=None):
        """Multi-level approval workflow"""
        activity = self.get_object()
        serializer = ActivityApprovalActionSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        action = serializer.validated_data['action']
        comments = serializer.validated_data.get('comments', '')
        budget_approved = serializer.validated_data.get('budget_approved')
        user = request.user

        # Determine approval level
        approval_level = None

        if activity.status == 'supervisor_review' and user.is_supervisor() and activity.supervisor == user:
            approval_level = 'supervisor'
        elif activity.status == 'finance_review' and user.is_finance_manager():
            approval_level = 'finance'
        elif activity.status == 'director_review' and user.is_director():
            approval_level = 'director'
        elif activity.status == 'ceo_approval' and user.is_ceo():
            approval_level = 'ceo'
        elif user.is_ceo():
            # CEO can override
            approval_level = 'ceo'
        else:
            return Response({
                'error': 'Not authorized to approve at this stage',
                'current_status': activity.status
            }, status=status.HTTP_403_FORBIDDEN)

        # Create approval record
        approval = ActivityApproval.objects.create(
            activity=activity,
            approver=user,
            approval_level=approval_level,
            action=action,
            comments=comments,
            budget_approved=budget_approved
        )

        # Update activity status
        if action == 'approve':
            if approval_level == 'supervisor':
                activity.status = 'finance_review'
                activity.supervisor_approved_at = timezone.now()
                activity.supervisor_comments = comments
                # Notify finance
                # Find finance managers
                from apps.authentication.models import UserRole
                finance_users = User.objects.filter(user_roles__role__name='finance_manager')
                for fu in finance_users:
                    create_notification(
                        user=fu,
                        title="Activity Pending Finance Review",
                        message=f"{activity.title} approved by supervisor, requires budget review",
                        notification_type='activity_approval',
                        related_object=activity
                    )

            elif approval_level == 'finance':
                activity.status = 'director_review'
                activity.finance_manager = user
                activity.finance_reviewed_at = timezone.now()
                activity.finance_comments = comments
                activity.budget_approved = budget_approved or activity.total_budget
                # Notify director
                if activity.employee.department and activity.employee.department.director:
                    activity.director = activity.employee.department.director
                    create_notification(
                        user=activity.director,
                        title="Activity Pending Director Review",
                        message=f"{activity.title} approved by finance, requires strategic review",
                        notification_type='activity_approval',
                        related_object=activity
                    )

            elif approval_level == 'director':
                activity.status = 'ceo_approval'
                activity.director = user
                activity.director_approved_at = timezone.now()
                activity.director_comments = comments
                # Notify CEO
                from apps.authentication.models import UserRole
                ceo_users = User.objects.filter(user_roles__role__name='ceo')
                for cu in ceo_users:
                    create_notification(
                        user=cu,
                        title="Activity Pending CEO Approval",
                        message=f"{activity.title} approved by director, requires final approval",
                        notification_type='activity_approval',
                        related_object=activity
                    )

            elif approval_level == 'ceo':
                activity.status = 'approved'
                activity.ceo = user
                activity.ceo_approved_at = timezone.now()
                activity.ceo_comments = comments

        elif action == 'reject':
            if approval_level == 'supervisor':
                activity.status = 'supervisor_rejected'
            elif approval_level == 'finance':
                activity.status = 'finance_rejected'
            elif approval_level == 'director':
                activity.status = 'director_rejected'
            elif approval_level == 'ceo':
                activity.status = 'ceo_rejected'

        elif action == 'request_changes':
            if approval_level == 'supervisor':
                activity.status = 'supervisor_rejected'
            elif approval_level == 'finance':
                activity.status = 'finance_rejected'
            elif approval_level == 'director':
                activity.status = 'director_rejected'
            elif approval_level == 'ceo':
                activity.status = 'ceo_rejected'

        elif action == 'forward':
            # Skip to next level
            if approval_level == 'supervisor':
                activity.status = 'director_review'
            elif approval_level == 'finance':
                activity.status = 'ceo_approval'
            elif approval_level == 'director':
                activity.status = 'approved'

        activity.save()

        # Notify creator
        create_notification(
            user=activity.created_by,
            title=f"Activity {action.title()}ed",
            message=f"Your activity '{activity.title}' was {action}ed at {approval_level} level",
            notification_type='activity_status',
            related_object=activity
        )

        return Response({
            'message': f'Activity {action}ed at {approval_level} level',
            'new_status': activity.status,
            'approval': ActivityApprovalSerializer(approval).data,
            'activity': ActivityDetailSerializer(activity, context={'request': request}).data
        })

    @action(detail=True, methods=['post'])
    def start_execution(self, request, pk=None):
        """Start activity execution"""
        activity = self.get_object()

        if activity.status != 'approved':
            return Response({'error': 'Activity must be approved first'}, status=status.HTTP_400_BAD_REQUEST)

        if not (request.user == activity.created_by or request.user.is_staff or request.user == activity.supervisor):
            return Response({'error': 'Permission denied'}, status=status.HTTP_403_FORBIDDEN)

        activity.status = 'execution'
        activity.actual_start_date = timezone.now()
        activity.save()

        return Response({
            'message': 'Activity execution started',
            'activity': ActivityDetailSerializer(activity, context={'request': request}).data
        })

    @action(detail=True, methods=['post'])
    def add_progress(self, request, pk=None):
        """Add progress update"""
        activity = self.get_object()

        if activity.status != 'execution':
            return Response({'error': 'Activity must be in execution'}, status=status.HTTP_400_BAD_REQUEST)

        serializer = ActivityProgressUpdateCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        progress = ActivityProgressUpdate.objects.create(
            activity=activity,
            updated_by=request.user,
            **serializer.validated_data
        )

        # Update completion percentage
        activity.completion_percentage = serializer.validated_data.get('progress_percentage', activity.completion_percentage)
        activity.save()

        return Response({
            'message': 'Progress updated',
            'progress': ActivityProgressUpdateSerializer(progress).data
        })

    @action(detail=True, methods=['post'])
    def complete(self, request, pk=None):
        """Mark activity as completed"""
        activity = self.get_object()

        if activity.status != 'execution':
            return Response({'error': 'Activity must be in execution'}, status=status.HTTP_400_BAD_REQUEST)

        if not (request.user == activity.created_by or request.user.is_staff or request.user == activity.supervisor):
            return Response({'error': 'Permission denied'}, status=status.HTTP_403_FORBIDDEN)

        activity.status = 'completed'
        activity.actual_end_date = timezone.now()
        activity.completion_percentage = 100
        activity.save()

        return Response({
            'message': 'Activity marked as completed',
            'activity': ActivityDetailSerializer(activity, context={'request': request}).data
        })

    @action(detail=True, methods=['post'])
    def submit_report(self, request, pk=None):
        """Submit post-activity report"""
        activity = self.get_object()

        if activity.status != 'completed':
            return Response({'error': 'Activity must be completed first'}, status=status.HTTP_400_BAD_REQUEST)

        if activity.report:
            return Response({'error': 'Report already submitted'}, status=status.HTTP_400_BAD_REQUEST)

        serializer = ActivityReportCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        # Calculate variance
        actual_expenses = serializer.validated_data.get('actual_expenses', 0)
        variance = activity.total_budget - actual_expenses

        report = ActivityReport.objects.create(
            activity=activity,
            submitted_by=request.user,
            variance=variance,
            **serializer.validated_data
        )

        return Response({
            'message': 'Activity report submitted',
            'report': ActivityReportSerializer(report).data
        })

    @action(detail=False, methods=['get'])
    def pending_approvals(self, request):
        """Get activities pending user's approval"""
        user = request.user

        if user.is_ceo():
            activities = Activity.objects.filter(status='ceo_approval')
        elif user.is_director():
            activities = Activity.objects.filter(status='director_review')
        elif user.is_finance_manager():
            activities = Activity.objects.filter(status='finance_review')
        elif user.is_supervisor():
            activities = Activity.objects.filter(status='supervisor_review', supervisor=user)
        else:
            return Response([])

        serializer = ActivityListSerializer(activities, many=True)
        return Response(serializer.data)

    @action(detail=False, methods=['get'])
    def statistics(self, request):
        """Activity statistics"""
        from django.db.models import Count, Sum, Avg

        base_query = Activity.objects.all()

        if request.user.is_supervisor():
            base_query = base_query.filter(Q(supervisor=request.user) | Q(created_by=request.user))
        elif hasattr(request.user, 'employee_profile'):
            base_query = base_query.filter(staff_involved=request.user.employee_profile)

        stats = {
            'total': base_query.count(),
            'by_status': dict(base_query.values('status').annotate(count=Count('id')).values_list('status', 'count')),
            'by_priority': dict(base_query.values('priority').annotate(count=Count('id')).values_list('priority', 'count')),
            'by_type': dict(base_query.values('activity_type').annotate(count=Count('id')).values_list('activity_type', 'count')),
            'total_budget': base_query.aggregate(total=Sum('total_budget'))['total'] or 0,
            'avg_budget': base_query.aggregate(avg=Avg('total_budget'))['avg'] or 0,
            'pending_approval': base_query.filter(status__in=['supervisor_review', 'finance_review', 'director_review', 'ceo_approval']).count(),
            'in_execution': base_query.filter(status='execution').count(),
            'completed_this_month': base_query.filter(status='completed', actual_end_date__month=date.today().month).count(),
        }

        return Response(stats)


class ActivityStaffViewSet(viewsets.ModelViewSet):
    """Manage activity staff"""
    queryset = ActivityStaff.objects.all()
    serializer_class = ActivityStaffSerializer
    permission_classes = [IsAuthenticated]

    def get_permissions(self):
        if self.action in ['create', 'update', 'partial_update', 'destroy']:
            return [IsSupervisor() | IsAdmin()]
        return super().get_permissions()


class ActivityBudgetViewSet(viewsets.ModelViewSet):
    """Manage activity budget items"""
    queryset = ActivityBudget.objects.all()
    serializer_class = ActivityBudgetSerializer
    permission_classes = [IsAuthenticated]

    def get_permissions(self):
        if self.action in ['create', 'update', 'partial_update', 'destroy']:
            return [IsFinanceManager() | IsAdmin()]
        return super().get_permissions()
