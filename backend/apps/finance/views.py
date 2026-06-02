"""
NGORA Finance Views with Payment Workflow
"""
from rest_framework import viewsets, status, filters
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from django.db.models import Q, Sum, Count
from django_filters.rest_framework import DjangoFilterBackend
from django.utils import timezone
from datetime import date
import uuid

from .models import BudgetPeriod, DepartmentBudget, Payment, PaymentDocument, ExpenseClaim
from .serializers import (
    BudgetPeriodSerializer, DepartmentBudgetSerializer,
    PaymentListSerializer, PaymentDetailSerializer, PaymentCreateSerializer, PaymentApprovalSerializer,
    PaymentDocumentSerializer, ExpenseClaimSerializer, ExpenseClaimCreateSerializer
)
from apps.authentication.permissions import (
    IsFinanceManager, IsDirector, IsCEO, IsAdmin, IsSupervisor
)
from apps.notifications.utils import create_notification


class BudgetPeriodViewSet(viewsets.ModelViewSet):
    """Budget period management"""
    queryset = BudgetPeriod.objects.all()
    serializer_class = BudgetPeriodSerializer
    permission_classes = [IsAuthenticated]

    def get_permissions(self):
        if self.action in ['create', 'update', 'partial_update', 'destroy']:
            return [IsFinanceManager() | IsCEO() | IsAdmin()]
        return super().get_permissions()


class DepartmentBudgetViewSet(viewsets.ModelViewSet):
    """Department budget allocation"""
    queryset = DepartmentBudget.objects.all()
    serializer_class = DepartmentBudgetSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ['budget_period', 'department']

    def get_permissions(self):
        if self.action in ['create', 'update', 'partial_update', 'destroy']:
            return [IsFinanceManager() | IsCEO() | IsAdmin()]
        return super().get_permissions()

    @action(detail=False, methods=['get'])
    def utilization(self, request):
        """Budget utilization report"""
        budgets = self.get_queryset()
        if request.query_params.get('department'):
            budgets = budgets.filter(department_id=request.query_params.get('department'))

        data = []
        for budget in budgets:
            data.append({
                'department': budget.department.name,
                'period': budget.budget_period.name,
                'allocated': str(budget.allocated_amount),
                'spent': str(budget.spent_amount),
                'remaining': str(budget.remaining_amount),
                'utilization_percentage': round((budget.spent_amount / budget.allocated_amount) * 100, 2) if budget.allocated_amount else 0
            })

        return Response(data)


class PaymentViewSet(viewsets.ModelViewSet):
    """Payment processing with approval workflow"""
    queryset = Payment.objects.all()
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['status', 'payment_type', 'employee', 'activity']
    search_fields = ['title', 'description', 'payment_number', 'vendor_name']
    ordering_fields = ['created_at', 'amount', 'status']

    def get_serializer_class(self):
        if self.action == 'create':
            return PaymentCreateSerializer
        elif self.action == 'retrieve':
            return PaymentDetailSerializer
        return PaymentListSerializer

    def get_permissions(self):
        if self.action == 'create':
            return [IsAuthenticated()]
        elif self.action in ['update', 'partial_update', 'destroy']:
            return [IsFinanceManager() | IsAdmin()]
        elif self.action == 'approve':
            return [IsFinanceManager() | IsDirector() | IsCEO()]
        elif self.action == 'process':
            return [IsFinanceManager() | IsAdmin()]
        elif self.action == 'upload_proof':
            return [IsFinanceManager() | IsAdmin()]
        elif self.action == 'verify':
            return [IsDirector() | IsCEO() | IsAdmin()]
        return [IsAuthenticated()]

    def get_queryset(self):
        user = self.request.user

        if user.is_ceo() or user.is_staff:
            return Payment.objects.all()
        elif user.is_director():
            return Payment.objects.filter(
                Q(director=user) |
                Q(status__in=['director_approval', 'ceo_approval', 'approved', 'processing', 'completed'])
            )
        elif user.is_finance_manager():
            return Payment.objects.filter(
                Q(finance_manager=user) |
                Q(status__in=['finance_review', 'director_approval', 'ceo_approval', 'approved', 'processing', 'completed'])
            )
        elif user.is_supervisor():
            return Payment.objects.filter(
                Q(requested_by=user) |
                Q(employee__supervisor=user)
            )
        elif hasattr(user, 'employee_profile'):
            return Payment.objects.filter(employee=user.employee_profile)

        return Payment.objects.filter(requested_by=user)

    def perform_create(self, serializer):
        payment_num = f"PAY-{timezone.now().year}-{uuid.uuid4().hex[:8].upper()}"
        payment = serializer.save(
            requested_by=self.request.user,
            payment_number=payment_num,
            status='pending'
        )

        # Handle documents
        files = self.request.FILES.getlist('documents')
        titles = self.request.data.getlist('document_titles', [])

        for i, file in enumerate(files):
            title = titles[i] if i < len(titles) else file.name
            PaymentDocument.objects.create(
                payment=payment,
                document_type='other',
                title=title,
                file=file,
                uploaded_by=self.request.user
            )

        # Notify finance managers
        from apps.authentication.models import User
        finance_users = User.objects.filter(user_roles__role__name='finance_manager')
        for fu in finance_users:
            create_notification(
                user=fu,
                title="New Payment Request",
                message=f"Payment request {payment.payment_number} for {payment.amount} {payment.currency}",
                notification_type='payment_request',
                related_object=payment
            )

    @action(detail=True, methods=['post'])
    def submit(self, request, pk=None):
        """Submit payment for approval"""
        payment = self.get_object()

        if payment.requested_by != request.user and not request.user.is_staff:
            return Response({'error': 'Only requester can submit'}, status=status.HTTP_403_FORBIDDEN)

        if payment.status != 'pending':
            return Response({'error': 'Payment already submitted'}, status=status.HTTP_400_BAD_REQUEST)

        payment.status = 'finance_review'
        payment.save()

        return Response({
            'message': 'Payment submitted for finance review',
            'payment': PaymentDetailSerializer(payment, context={'request': request}).data
        })

    @action(detail=True, methods=['post'], permission_classes=[IsFinanceManager | IsDirector | IsCEO])
    def approve(self, request, pk=None):
        """Multi-level payment approval"""
        payment = self.get_object()
        serializer = PaymentApprovalSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        action = serializer.validated_data['action']
        comments = serializer.validated_data.get('comments', '')
        user = request.user

        # Determine approval level
        if payment.status == 'finance_review' and user.is_finance_manager():
            if action == 'approve':
                payment.status = 'director_approval'
                payment.finance_manager = user
                payment.finance_reviewed_at = timezone.now()
                payment.finance_comments = comments
                # Notify directors
                from apps.authentication.models import User
                directors = User.objects.filter(user_roles__role__name='director')
                for d in directors:
                    create_notification(
                        user=d,
                        title="Payment Pending Director Approval",
                        message=f"Payment {payment.payment_number} approved by finance",
                        notification_type='payment_approval',
                        related_object=payment
                    )
            else:
                payment.status = 'rejected'
                payment.finance_comments = comments

        elif payment.status == 'director_approval' and user.is_director():
            if action == 'approve':
                payment.status = 'ceo_approval'
                payment.director = user
                payment.director_approved_at = timezone.now()
                payment.director_comments = comments
                # Notify CEO
                from apps.authentication.models import User
                ceos = User.objects.filter(user_roles__role__name='ceo')
                for c in ceos:
                    create_notification(
                        user=c,
                        title="Payment Pending CEO Approval",
                        message=f"Payment {payment.payment_number} approved by director",
                        notification_type='payment_approval',
                        related_object=payment
                    )
            else:
                payment.status = 'rejected'
                payment.director_comments = comments

        elif payment.status == 'ceo_approval' and user.is_ceo():
            if action == 'approve':
                payment.status = 'approved'
                payment.ceo = user
                payment.ceo_approved_at = timezone.now()
                payment.ceo_comments = comments
            else:
                payment.status = 'rejected'
                payment.ceo_comments = comments

        elif user.is_ceo():
            # CEO override
            if action == 'approve':
                payment.status = 'approved'
                payment.ceo = user
                payment.ceo_approved_at = timezone.now()
                payment.ceo_comments = comments
            else:
                payment.status = 'rejected'

        else:
            return Response({
                'error': 'Not authorized to approve at this stage',
                'current_status': payment.status
            }, status=status.HTTP_403_FORBIDDEN)

        payment.save()

        # Notify requester
        create_notification(
            user=payment.requested_by,
            title=f"Payment {action.title()}ed",
            message=f"Your payment request {payment.payment_number} was {action}ed",
            notification_type='payment_status',
            related_object=payment
        )

        return Response({
            'message': f'Payment {action}ed',
            'new_status': payment.status,
            'payment': PaymentDetailSerializer(payment, context={'request': request}).data
        })

    @action(detail=True, methods=['post'], permission_classes=[IsFinanceManager | IsAdmin])
    def process(self, request, pk=None):
        """Process approved payment"""
        payment = self.get_object()

        if payment.status != 'approved':
            return Response({'error': 'Payment must be approved first'}, status=status.HTTP_400_BAD_REQUEST)

        payment.status = 'processing'
        payment.processed_by = request.user
        payment.processed_at = timezone.now()
        payment.transaction_reference = request.data.get('transaction_reference', '')
        payment.save()

        return Response({
            'message': 'Payment processing initiated',
            'payment': PaymentDetailSerializer(payment, context={'request': request}).data
        })

    @action(detail=True, methods=['post'], permission_classes=[IsFinanceManager | IsAdmin])
    def upload_proof(self, request, pk=None):
        """Upload proof of payment"""
        payment = self.get_object()

        if 'proof' not in request.FILES:
            return Response({'error': 'Proof file required'}, status=status.HTTP_400_BAD_REQUEST)

        payment.proof_of_payment = request.FILES['proof']
        payment.proof_uploaded_by = request.user
        payment.proof_uploaded_at = timezone.now()
        payment.status = 'completed'
        payment.save()

        return Response({
            'message': 'Proof of payment uploaded',
            'payment': PaymentDetailSerializer(payment, context={'request': request}).data
        })

    @action(detail=True, methods=['post'], permission_classes=[IsDirector | IsCEO | IsAdmin])
    def verify(self, request, pk=None):
        """Verify completed payment"""
        payment = self.get_object()

        if payment.status != 'completed':
            return Response({'error': 'Payment must be completed first'}, status=status.HTTP_400_BAD_REQUEST)

        payment.verified_by = request.user
        payment.verified_at = timezone.now()
        payment.save()

        return Response({
            'message': 'Payment verified',
            'payment': PaymentDetailSerializer(payment, context={'request': request}).data
        })

    @action(detail=False, methods=['get'])
    def pending_approvals(self, request):
        """Get payments pending user's approval"""
        user = request.user

        if user.is_ceo():
            payments = Payment.objects.filter(status='ceo_approval')
        elif user.is_director():
            payments = Payment.objects.filter(status='director_approval')
        elif user.is_finance_manager():
            payments = Payment.objects.filter(status='finance_review')
        else:
            return Response([])

        serializer = PaymentListSerializer(payments, many=True)
        return Response(serializer.data)

    @action(detail=False, methods=['get'])
    def statistics(self, request):
        """Payment statistics"""
        from django.db.models import Sum, Avg

        base_query = Payment.objects.all()

        if request.user.is_finance_manager() or request.user.is_director() or request.user.is_ceo():
            pass  # Full access
        elif hasattr(request.user, 'employee_profile'):
            base_query = base_query.filter(employee=request.user.employee_profile)
        else:
            base_query = base_query.filter(requested_by=request.user)

        stats = {
            'total_payments': base_query.count(),
            'total_amount': str(base_query.aggregate(total=Sum('amount'))['total'] or 0),
            'by_status': dict(base_query.values('status').annotate(count=Count('id')).values_list('status', 'count')),
            'by_type': dict(base_query.values('payment_type').annotate(count=Count('id')).values_list('payment_type', 'count')),
            'pending_approval': base_query.filter(status__in=['finance_review', 'director_approval', 'ceo_approval']).count(),
            'completed_this_month': base_query.filter(status='completed', processed_at__month=date.today().month).count(),
            'avg_amount': str(base_query.aggregate(avg=Avg('amount'))['avg'] or 0),
        }

        return Response(stats)


class PaymentDocumentViewSet(viewsets.ModelViewSet):
    """Payment document management"""
    queryset = PaymentDocument.objects.all()
    serializer_class = PaymentDocumentSerializer
    permission_classes = [IsAuthenticated]

    def perform_create(self, serializer):
        serializer.save(uploaded_by=self.request.user)


class ExpenseClaimViewSet(viewsets.ModelViewSet):
    """Expense claim management"""
    queryset = ExpenseClaim.objects.all()
    filter_backends = [DjangoFilterBackend, filters.OrderingFilter]
    filterset_fields = ['status', 'category', 'employee']
    ordering_fields = ['created_at', 'expense_date', 'amount']

    def get_serializer_class(self):
        if self.action == 'create':
            return ExpenseClaimCreateSerializer
        return ExpenseClaimSerializer

    def get_permissions(self):
        if self.action == 'create':
            return [IsAuthenticated()]
        elif self.action in ['update', 'partial_update', 'destroy']:
            return [IsAuthenticated()]
        elif self.action == 'approve':
            return [IsSupervisor() | IsFinanceManager()]
        return [IsAuthenticated()]

    def get_queryset(self):
        user = self.request.user

        if user.is_ceo() or user.is_staff or user.is_finance_manager():
            return ExpenseClaim.objects.all()
        elif user.is_director():
            return ExpenseClaim.objects.filter(employee__department__director=user)
        elif user.is_supervisor():
            return ExpenseClaim.objects.filter(employee__supervisor=user)
        elif hasattr(user, 'employee_profile'):
            return ExpenseClaim.objects.filter(employee=user.employee_profile)

        return ExpenseClaim.objects.none()

    def perform_create(self, serializer):
        claim_num = f"EXP-{timezone.now().year}-{uuid.uuid4().hex[:8].upper()}"

        employee = self.request.user.employee_profile
        claim = serializer.save(
            employee=employee,
            claim_number=claim_num,
            supervisor=employee.supervisor if employee else None
        )

        # Notify supervisor
        if claim.supervisor:
            create_notification(
                user=claim.supervisor,
                title="New Expense Claim",
                message=f"{employee.get_full_name()} submitted expense claim of {claim.amount}",
                notification_type='expense_claim',
                related_object=claim
            )

    @action(detail=True, methods=['post'])
    def approve(self, request, pk=None):
        """Approve expense claim"""
        claim = self.get_object()
        action = request.data.get('action', 'approve')

        if claim.status == 'pending' and request.user == claim.supervisor:
            if action == 'approve':
                claim.status = 'finance_review'
                claim.supervisor_approved_at = timezone.now()
                # Notify finance
                from apps.authentication.models import User
                finance_users = User.objects.filter(user_roles__role__name='finance_manager')
                for fu in finance_users:
                    create_notification(
                        user=fu,
                        title="Expense Claim Pending Finance Review",
                        message=f"Claim {claim.claim_number} approved by supervisor",
                        notification_type='expense_claim',
                        related_object=claim
                    )
            else:
                claim.status = 'rejected'

        elif claim.status == 'finance_review' and request.user.is_finance_manager():
            if action == 'approve':
                claim.status = 'approved'
                claim.finance_manager = request.user
                claim.finance_approved_at = timezone.now()

                # Create payment
                payment = Payment.objects.create(
                    payment_type='reimbursement',
                    title=f"Expense Reimbursement - {claim.claim_number}",
                    description=claim.description,
                    amount=claim.amount,
                    employee=claim.employee,
                    requested_by=request.user,
                    status='approved',
                    finance_manager=request.user,
                    finance_reviewed_at=timezone.now()
                )
                claim.payment = payment
            else:
                claim.status = 'rejected'

        else:
            return Response({'error': 'Not authorized'}, status=status.HTTP_403_FORBIDDEN)

        claim.save()

        create_notification(
            user=claim.employee.user,
            title=f"Expense Claim {action.title()}ed",
            message=f"Your claim {claim.claim_number} was {action}ed",
            notification_type='expense_status',
            related_object=claim
        )

        return Response({
            'message': f'Expense claim {action}ed',
            'claim': ExpenseClaimSerializer(claim, context={'request': request}).data
        })
