"""
NGORA Activities Serializers
"""
from rest_framework import serializers
from .models import Activity, ActivityApproval, ActivityStaff, ActivityBudget, ActivityReport, ActivityProgressUpdate


class ActivityBudgetSerializer(serializers.ModelSerializer):
    category_display = serializers.CharField(source='get_category_display', read_only=True)

    class Meta:
        model = ActivityBudget
        fields = ['id', 'activity', 'item_name', 'category', 'category_display',
                  'quantity', 'unit_cost', 'total_cost', 'notes']
        read_only_fields = ['id', 'total_cost']


class ActivityStaffSerializer(serializers.ModelSerializer):
    employee_name = serializers.CharField(source='employee.get_full_name', read_only=True)
    employee_number = serializers.CharField(source='employee.employee_number', read_only=True)

    class Meta:
        model = ActivityStaff
        fields = ['id', 'activity', 'employee', 'employee_name', 'employee_number',
                  'role_in_activity', 'attended', 'check_in_time', 'check_out_time',
                  'tasks_completed', 'performance_notes', 'rating']


class ActivityApprovalSerializer(serializers.ModelSerializer):
    approver_name = serializers.CharField(source='approver.get_full_name', read_only=True)
    approval_level_display = serializers.CharField(source='get_approval_level_display', read_only=True)
    action_display = serializers.CharField(source='get_action_display', read_only=True)

    class Meta:
        model = ActivityApproval
        fields = ['id', 'activity', 'approver', 'approver_name', 'approval_level',
                  'approval_level_display', 'action', 'action_display', 'comments',
                  'budget_approved', 'approved_at']
        read_only_fields = ['id', 'approver', 'approved_at']


class ActivityProgressUpdateSerializer(serializers.ModelSerializer):
    updated_by_name = serializers.CharField(source='updated_by.get_full_name', read_only=True)

    class Meta:
        model = ActivityProgressUpdate
        fields = ['id', 'activity', 'update_text', 'progress_percentage',
                  'expenses_incurred', 'photos', 'updated_by', 'updated_by_name', 'created_at']
        read_only_fields = ['id', 'updated_by', 'created_at']


class ActivityReportSerializer(serializers.ModelSerializer):
    submitted_by_name = serializers.CharField(source='submitted_by.get_full_name', read_only=True)
    evaluator_name = serializers.CharField(source='evaluator.get_full_name', read_only=True)

    class Meta:
        model = ActivityReport
        fields = ['id', 'activity', 'summary', 'objectives_achieved', 'challenges_faced',
                  'lessons_learned', 'beneficiaries_reached', 'outcomes',
                  'actual_expenses', 'variance', 'variance_explanation',
                  'photos', 'success_rating', 'evaluator', 'evaluator_name',
                  'evaluated_at', 'submitted_by', 'submitted_by_name', 'submitted_at']
        read_only_fields = ['id', 'submitted_by', 'submitted_at', 'evaluated_at']


class ActivityListSerializer(serializers.ModelSerializer):
    created_by_name = serializers.CharField(source='created_by.get_full_name', read_only=True)
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    priority_display = serializers.CharField(source='get_priority_display', read_only=True)
    activity_type_display = serializers.CharField(source='get_activity_type_display', read_only=True)
    current_approver = serializers.CharField(read_only=True)
    is_editable = serializers.BooleanField(read_only=True)
    days_remaining = serializers.IntegerField(read_only=True)
    staff_count = serializers.IntegerField(source='staff_involved.count', read_only=True)

    class Meta:
        model = Activity
        fields = ['id', 'activity_number', 'title', 'location', 'start_date', 'end_date',
                  'priority', 'priority_display', 'activity_type', 'activity_type_display',
                  'total_budget', 'status', 'status_display', 'current_approver',
                  'is_editable', 'days_remaining', 'staff_count',
                  'requires_transport', 'completion_percentage',
                  'created_by', 'created_by_name', 'created_at']


class ActivityDetailSerializer(serializers.ModelSerializer):
    created_by_name = serializers.CharField(source='created_by.get_full_name', read_only=True)
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    priority_display = serializers.CharField(source='get_priority_display', read_only=True)
    activity_type_display = serializers.CharField(source='get_activity_type_display', read_only=True)
    current_approver = serializers.CharField(read_only=True)
    is_editable = serializers.BooleanField(read_only=True)
    can_execute = serializers.BooleanField(read_only=True)
    days_remaining = serializers.IntegerField(read_only=True)

    supervisor_name = serializers.CharField(source='supervisor.get_full_name', read_only=True)
    finance_manager_name = serializers.CharField(source='finance_manager.get_full_name', read_only=True)
    director_name = serializers.CharField(source='director.get_full_name', read_only=True)
    ceo_name = serializers.CharField(source='ceo.get_full_name', read_only=True)

    staff_involved = ActivityStaffSerializer(many=True, read_only=True)
    budget_items = ActivityBudgetSerializer(many=True, read_only=True)
    approvals = ActivityApprovalSerializer(many=True, read_only=True)
    progress_updates = ActivityProgressUpdateSerializer(many=True, read_only=True)
    report = ActivityReportSerializer(read_only=True)

    class Meta:
        model = Activity
        fields = ['id', 'activity_number', 'title', 'description', 'purpose',
                  'location', 'location_coordinates', 'start_date', 'end_date',
                  'priority', 'priority_display', 'activity_type', 'activity_type_display',
                  'total_budget', 'budget_breakdown',
                  'staff_involved', 'supervisor', 'supervisor_name',
                  'requires_transport', 'vehicle_assigned', 'driver_assigned',
                  'status', 'status_display', 'current_approver', 'is_editable',
                  'can_execute', 'days_remaining',
                  'supervisor_approved_at', 'supervisor_comments',
                  'finance_manager', 'finance_manager_name', 'finance_reviewed_at',
                  'finance_comments', 'budget_approved',
                  'director', 'director_name', 'director_approved_at', 'director_comments',
                  'ceo', 'ceo_name', 'ceo_approved_at', 'ceo_comments',
                  'actual_start_date', 'actual_end_date', 'completion_percentage',
                  'budget_items', 'approvals', 'progress_updates', 'report',
                  'created_by', 'created_by_name', 'created_at', 'updated_at']


class ActivityCreateSerializer(serializers.ModelSerializer):
    budget_items = ActivityBudgetSerializer(many=True, write_only=True, required=False)
    staff_ids = serializers.ListField(child=serializers.UUIDField(), write_only=True, required=False)

    class Meta:
        model = Activity
        fields = ['title', 'description', 'purpose', 'location', 'location_coordinates',
                  'start_date', 'end_date', 'priority', 'activity_type',
                  'total_budget', 'budget_breakdown', 'requires_transport',
                  'budget_items', 'staff_ids']

    def validate(self, data):
        if data['start_date'] > data['end_date']:
            raise serializers.ValidationError("End date must be after start date")

        # Validate budget items sum
        if data.get('budget_items'):
            total = sum(item['quantity'] * item['unit_cost'] for item in data['budget_items'])
            if total > data['total_budget']:
                raise serializers.ValidationError(f"Budget items total ({total}) exceeds total budget ({data['total_budget']})")

        return data


class ActivityApprovalActionSerializer(serializers.Serializer):
    action = serializers.ChoiceField(choices=['approve', 'reject', 'request_changes', 'forward'])
    comments = serializers.CharField(required=False, allow_blank=True)
    budget_approved = serializers.DecimalField(max_digits=12, decimal_places=2, required=False, allow_null=True)

    def validate(self, data):
        if data['action'] in ['reject', 'request_changes'] and not data.get('comments'):
            raise serializers.ValidationError("Comments required when rejecting or requesting changes")
        return data


class ActivityProgressUpdateCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = ActivityProgressUpdate
        fields = ['update_text', 'progress_percentage', 'expenses_incurred', 'photos']


class ActivityReportCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = ActivityReport
        fields = ['summary', 'objectives_achieved', 'challenges_faced', 'lessons_learned',
                  'beneficiaries_reached', 'outcomes', 'actual_expenses',
                  'variance_explanation', 'photos', 'success_rating']
