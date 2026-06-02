"""
NGORA Finance URLs
"""
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import BudgetPeriodViewSet, DepartmentBudgetViewSet, PaymentViewSet, PaymentDocumentViewSet, ExpenseClaimViewSet

router = DefaultRouter()
router.register(r'budget-periods', BudgetPeriodViewSet, basename='budget-period')
router.register(r'department-budgets', DepartmentBudgetViewSet, basename='department-budget')
router.register(r'payments', PaymentViewSet, basename='payment')
router.register(r'payment-documents', PaymentDocumentViewSet, basename='payment-document')
router.register(r'expense-claims', ExpenseClaimViewSet, basename='expense-claim')

urlpatterns = [
    path('', include(router.urls)),
]
