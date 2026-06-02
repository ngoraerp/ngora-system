"""
NGORA Reports Views with Approval Workflow
"""
from rest_framework import viewsets, status, filters
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from django.db.models import Q, Count, Avg
from django_filters.rest_framework import DjangoFilterBackend
from django.utils import timezone
from datetime import date, timedelta

from .models import EmployeeReport, ReportReview, ReportFile
from .serializers import (
    EmployeeReportListSerializer, EmployeeReportDetailSerializer,
    EmployeeReportCreateSerializer, ReportReviewSerializer,
    ReportFileSerializer, ReportReviewActionSerializer
)
from apps.authentication.permissions import (
    IsSupervisor, IsDirector, IsCEO, IsAdmin, NoSelfApproval
)
from apps.hr.models import Employee


class EmployeeReportViewSet(viewsets.ModelViewSet):
    """Employee report management with multi-level approval"""
    queryset = EmployeeReport.objects.all()
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['employee', 'report_type', 'status', 'period_start']
    search_fields = ['title', 'summary', 'employee__first_name', 'employee__last_name']
    ordering_fields = ['created_at', 'period_start', 'status']

    def get_serializer_class(self):
        if self.action == 'create':
            return EmployeeReportCreateSerializer
        elif self.action == 'retrieve':
            return EmployeeReportDetailSerializer
        return EmployeeReportListSerializer

    def get_permissions(self):
        if self.action == 'create':
            return [IsAuthenticated()]
        elif self.action in ['update', 'partial_update', 'destroy']:
            return [IsAuthenticated()]  # Additional check in perform_update
        elif self.action == 'review':
            return [IsSupervisor() | IsDirector() | IsCEO()]
        return [IsAuthenticated()]

    def get_queryset(self):
        user = self.request.user

        if user.is_ceo() or user.is_staff:
            return EmployeeReport.objects.all()
        elif user.is_director():
            return EmployeeReport.objects.filter(
                Q(employee__department__director=user) |
                Q(status__in=['director_review', 'ceo_approval', 'approved', 'archived'])
            )
        elif user.is_supervisor():
            return EmployeeReport.objects.filter(
                Q(employee__supervisor=user) |
                Q(status__in=['supervisor_review', 'director_review', 'ceo_approval', 'approved'])
            )
        elif hasattr(user, 'employee_profile'):
            return EmployeeReport.objects.filter(employee=user.employee_profile)

        return EmployeeReport.objects.none()

    def perform_create(self, serializer):
        employee = self.request.user.employee_profile
        report = serializer.save(employee=employee, status='draft')

        # Handle file uploads
        files = self.request.FILES.getlist('files')
        titles = self.request.data.getlist('file_titles', [])

        for i, file in enumerate(files):
            title = titles[i] if i < len(titles) else file.name
            ReportFile.objects.create(
                report=report,
                file=file,
                title=title,
                uploaded_by=self.request.user
            )

    def perform_update(self, serializer):
        report = self.get_object()

        # Only allow editing if status permits
        if not report.is_editable:
            raise PermissionError("Report cannot be edited in current status")

        if report.employee.user != self.request.user and not self.request.user.is_staff:
            raise PermissionError("Can only edit own reports")

        serializer.save()

    @action(detail=True, methods=['post'])
    def submit(self, request, pk=None):
        """Submit report for review"""
        report = self.get_object()

        if report.employee.user != request.user:
            return Response({'error': 'Can only submit own reports'}, status=status.HTTP_403_FORBIDDEN)

        if not report.is_editable:
            return Response({'error': 'Report cannot be submitted'}, status=status.HTTP_400_BAD_REQUEST)

        # Set supervisor if not set
        if not report.supervisor and report.employee.supervisor:
            report.supervisor = report.employee.supervisor

        report.status = 'submitted'
        report.submitted_at = timezone.now()
        report.save()

        # Create notification
        from apps.notifications.utils import create_notification
        if report.supervisor:
            create_notification(
                user=report.supervisor,
                title=f"New Report Pending Review",
                message=f"{report.employee.get_full_name()} submitted {report.get_report_type_display()}",
                notification_type='report_submission',
                related_object=report
            )

        return Response({
            'message': 'Report submitted successfully',
            'report': EmployeeReportDetailSerializer(report, context={'request': request}).data
        })

    @action(detail=True, methods=['post'], permission_classes=[IsSupervisor | IsDirector | IsCEO])
    def review(self, request, pk=None):
        """Review report at appropriate level"""
        report = self.get_object()
        serializer = ReportReviewActionSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        action = serializer.validated_data['action']
        comments = serializer.validated_data.get('comments', '')
        rating = serializer.validated_data.get('rating')
        user = request.user

        # Determine review level based on current status and user role
        review_level = None

        if report.status == 'submitted' and user.is_supervisor() and report.employee.supervisor == user:
            review_level = 'supervisor'
        elif report.status == 'supervisor_review' and user.is_director():
            review_level = 'director'
        elif report.status == 'director_review' and user.is_ceo():
            review_level = 'ceo'
        elif user.is_ceo() and report.status in ['submitted', 'supervisor_review', 'director_review']:
            # CEO can approve at any stage
            review_level = 'ceo'
        else:
            return Response({
                'error': 'Not authorized to review at this stage',
                'current_status': report.status,
                'required_reviewer': report.current_reviewer
            }, status=status.HTTP_403_FORBIDDEN)

        # Create review record
        review = ReportReview.objects.create(
            report=report,
            reviewer=user,
            review_level=review_level,
            action=action,
            comments=comments,
            rating=rating
        )

        # Update report status
        if action == 'approve':
            if review_level == 'supervisor':
                report.status = 'supervisor_review'
                report.supervisor_reviewed_at = timezone.now()
                report.supervisor_comments = comments
                report.supervisor_rating = rating
                # Notify director
                if report.employee.department and report.employee.department.director:
                    report.director = report.employee.department.director
                    from apps.notifications.utils import create_notification
                    create_notification(
                        user=report.director,
                        title="Report Pending Director Review",
                        message=f"{report.employee.get_full_name()}'s report approved by supervisor",
                        notification_type='report_review',
                        related_object=report
                    )
            elif review_level == 'director':
                report.status = 'director_review'
                report.director_reviewed_at = timezone.now()
                report.director_comments = comments
                report.director_rating = rating
            elif review_level == 'ceo':
                report.status = 'approved'
                report.ceo_approved_at = timezone.now()
                report.ceo_comments = comments
                report.ceo = user
        elif action == 'reject':
            if review_level == 'supervisor':
                report.status = 'supervisor_rejected'
            elif review_level == 'director':
                report.status = 'director_rejected'
            elif review_level == 'ceo':
                report.status = 'ceo_rejected'
        elif action == 'request_changes':
            if review_level == 'supervisor':
                report.status = 'supervisor_rejected'
            elif review_level == 'director':
                report.status = 'director_rejected'
            elif review_level == 'ceo':
                report.status = 'ceo_rejected'
        elif action == 'forward':
            # Skip to next level
            if review_level == 'supervisor':
                report.status = 'director_review'
            elif review_level == 'director':
                report.status = 'ceo_approval'

        report.save()

        # Notify employee
        from apps.notifications.utils import create_notification
        create_notification(
            user=report.employee.user,
            title=f"Report {action.title()}ed",
            message=f"Your {report.get_report_type_display()} was {action}ed by {review_level}",
            notification_type='report_status',
            related_object=report
        )

        return Response({
            'message': f'Report {action}ed at {review_level} level',
            'new_status': report.status,
            'review': ReportReviewSerializer(review).data,
            'report': EmployeeReportDetailSerializer(report, context={'request': request}).data
        })

    @action(detail=True, methods=['post'])
    def archive(self, request, pk=None):
        """Archive approved report"""
        report = self.get_object()

        if report.status != 'approved':
            return Response({'error': 'Only approved reports can be archived'}, status=status.HTTP_400_BAD_REQUEST)

        if not (request.user.is_ceo() or request.user.is_staff or request.user == report.employee.user):
            return Response({'error': 'Permission denied'}, status=status.HTTP_403_FORBIDDEN)

        report.status = 'archived'
        report.save()

        return Response({'message': 'Report archived', 'report': EmployeeReportListSerializer(report).data})

    @action(detail=False, methods=['get'])
    def pending_reviews(self, request):
        """Get reports pending user's review"""
        user = request.user

        if user.is_ceo():
            reports = EmployeeReport.objects.filter(status='director_review')
        elif user.is_director():
            reports = EmployeeReport.objects.filter(
                status='supervisor_review',
                employee__department__director=user
            )
        elif user.is_supervisor():
            reports = EmployeeReport.objects.filter(
                status='submitted',
                employee__supervisor=user
            )
        else:
            return Response([])

        serializer = EmployeeReportListSerializer(reports, many=True)
        return Response(serializer.data)

    @action(detail=False, methods=['get'])
    def statistics(self, request):
        """Report statistics"""
        from django.db.models import Count

        user = request.user
        base_query = EmployeeReport.objects.all()

        if hasattr(user, 'employee_profile'):
            base_query = base_query.filter(employee=user.employee_profile)
        elif user.is_supervisor():
            base_query = base_query.filter(employee__supervisor=user)
        elif user.is_director():
            base_query = base_query.filter(employee__department__director=user)

        stats = {
            'total': base_query.count(),
            'by_status': dict(base_query.values('status').annotate(count=Count('id')).values_list('status', 'count')),
            'by_type': dict(base_query.values('report_type').annotate(count=Count('id')).values_list('report_type', 'count')),
            'pending_approval': base_query.filter(status__in=['submitted', 'supervisor_review', 'director_review']).count(),
            'approved_this_month': base_query.filter(
                status='approved',
                created_at__month=date.today().month
            ).count(),
        }

        return Response(stats)

    @action(detail=False, methods=['get'])
    def my_reports(self, request):
        """Get current user's reports"""
        try:
            employee = request.user.employee_profile
        except Employee.DoesNotExist:
            return Response({'error': 'Employee profile not found'}, status=status.HTTP_404_NOT_FOUND)

        reports = EmployeeReport.objects.filter(employee=employee).order_by('-created_at')
        serializer = EmployeeReportListSerializer(reports, many=True)
        return Response(serializer.data)


class ReportReviewViewSet(viewsets.ReadOnlyModelViewSet):
    """Report reviews - read only"""
    queryset = ReportReview.objects.all()
    serializer_class = ReportReviewSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ['report', 'review_level', 'reviewer']


class ReportFileViewSet(viewsets.ModelViewSet):
    """Report file attachments"""
    queryset = ReportFile.objects.all()
    serializer_class = ReportFileSerializer
    permission_classes = [IsAuthenticated]

    def perform_create(self, serializer):
        serializer.save(uploaded_by=self.request.user)
