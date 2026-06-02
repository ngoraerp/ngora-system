"""
NGORA Reports Serializers
"""
from rest_framework import serializers
from .models import EmployeeReport, ReportReview, ReportFile


class ReportFileSerializer(serializers.ModelSerializer):
    uploaded_by_name = serializers.CharField(source='uploaded_by.get_full_name', read_only=True)
    file_url = serializers.SerializerMethodField()

    class Meta:
        model = ReportFile
        fields = ['id', 'report', 'file', 'file_url', 'title', 'description', 'uploaded_by', 'uploaded_by_name', 'uploaded_at']
        read_only_fields = ['id', 'uploaded_by', 'uploaded_at']

    def get_file_url(self, obj):
        request = self.context.get('request')
        if obj.file and request:
            return request.build_absolute_uri(obj.file.url)
        return None


class ReportReviewSerializer(serializers.ModelSerializer):
    reviewer_name = serializers.CharField(source='reviewer.get_full_name', read_only=True)
    review_level_display = serializers.CharField(source='get_review_level_display', read_only=True)
    action_display = serializers.CharField(source='get_action_display', read_only=True)

    class Meta:
        model = ReportReview
        fields = ['id', 'report', 'reviewer', 'reviewer_name', 'review_level', 
                  'review_level_display', 'action', 'action_display', 'comments', 
                  'rating', 'reviewed_at']
        read_only_fields = ['id', 'reviewer', 'reviewed_at']


class EmployeeReportListSerializer(serializers.ModelSerializer):
    employee_name = serializers.CharField(source='employee.get_full_name', read_only=True)
    employee_number = serializers.CharField(source='employee.employee_number', read_only=True)
    report_type_display = serializers.CharField(source='get_report_type_display', read_only=True)
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    current_reviewer = serializers.CharField(read_only=True)
    is_editable = serializers.BooleanField(read_only=True)

    class Meta:
        model = EmployeeReport
        fields = ['id', 'employee', 'employee_name', 'employee_number', 'report_type',
                  'report_type_display', 'title', 'period_start', 'period_end',
                  'status', 'status_display', 'current_reviewer', 'is_editable',
                  'submitted_at', 'supervisor_rating', 'director_rating',
                  'created_at', 'updated_at']


class EmployeeReportDetailSerializer(serializers.ModelSerializer):
    employee_name = serializers.CharField(source='employee.get_full_name', read_only=True)
    employee_number = serializers.CharField(source='employee.employee_number', read_only=True)
    department = serializers.CharField(source='employee.department.name', read_only=True)
    report_type_display = serializers.CharField(source='get_report_type_display', read_only=True)
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    current_reviewer = serializers.CharField(read_only=True)
    is_editable = serializers.BooleanField(read_only=True)

    supervisor_name = serializers.CharField(source='supervisor.get_full_name', read_only=True)
    director_name = serializers.CharField(source='director.get_full_name', read_only=True)
    ceo_name = serializers.CharField(source='ceo.get_full_name', read_only=True)

    files = ReportFileSerializer(many=True, read_only=True)
    reviews = ReportReviewSerializer(many=True, read_only=True)

    class Meta:
        model = EmployeeReport
        fields = ['id', 'employee', 'employee_name', 'employee_number', 'department',
                  'report_type', 'report_type_display', 'title', 'summary',
                  'period_start', 'period_end', 'tasks_completed', 'challenges',
                  'achievements', 'next_week_plan', 'kpis_achieved', 'performance_analysis',
                  'recommendations', 'hours_worked', 'tasks_count', 'meetings_attended',
                  'status', 'status_display', 'current_reviewer', 'is_editable',
                  'submitted_at', 'supervisor', 'supervisor_name', 'supervisor_reviewed_at',
                  'supervisor_comments', 'supervisor_rating',
                  'director', 'director_name', 'director_reviewed_at',
                  'director_comments', 'director_rating',
                  'ceo', 'ceo_name', 'ceo_approved_at', 'ceo_comments',
                  'files', 'reviews', 'created_at', 'updated_at']
        read_only_fields = ['id', 'created_at', 'updated_at', 'submitted_at',
                           'supervisor_reviewed_at', 'director_reviewed_at', 'ceo_approved_at']


class EmployeeReportCreateSerializer(serializers.ModelSerializer):
    files = serializers.ListField(child=serializers.FileField(), write_only=True, required=False)
    file_titles = serializers.ListField(child=serializers.CharField(), write_only=True, required=False)

    class Meta:
        model = EmployeeReport
        fields = ['report_type', 'title', 'summary', 'period_start', 'period_end',
                  'tasks_completed', 'challenges', 'achievements', 'next_week_plan',
                  'kpis_achieved', 'performance_analysis', 'recommendations',
                  'hours_worked', 'tasks_count', 'meetings_attended',
                  'files', 'file_titles']

    def validate(self, data):
        if data['period_start'] > data['period_end']:
            raise serializers.ValidationError("Period end must be after start")

        # Validate report type content
        report_type = data['report_type']
        if report_type == 'weekly' and not data.get('tasks_completed'):
            raise serializers.ValidationError("Tasks completed required for weekly report")
        if report_type == 'monthly' and not data.get('performance_analysis'):
            raise serializers.ValidationError("Performance analysis required for monthly report")

        return data


class ReportReviewActionSerializer(serializers.Serializer):
    action = serializers.ChoiceField(choices=['approve', 'reject', 'request_changes', 'forward'])
    comments = serializers.CharField(required=False, allow_blank=True)
    rating = serializers.IntegerField(min_value=1, max_value=5, required=False, allow_null=True)

    def validate(self, data):
        if data['action'] in ['reject', 'request_changes'] and not data.get('comments'):
            raise serializers.ValidationError("Comments required when rejecting or requesting changes")
        return data
