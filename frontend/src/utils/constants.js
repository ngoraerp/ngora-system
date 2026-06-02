// NGORA System Constants

export const ROLES = {
  EMPLOYEE: 'employee',
  SUPERVISOR: 'supervisor',
  HR_OFFICER: 'hr_officer',
  HR_MANAGER: 'hr_manager',
  FINANCE_MANAGER: 'finance_manager',
  DIRECTOR: 'director',
  CEO: 'ceo',
  ADMIN: 'admin',
};

export const REPORT_TYPES = [
  { value: 'weekly', label: 'Weekly Report' },
  { value: 'monthly', label: 'Monthly Report' },
  { value: 'daily', label: 'Daily Work Log' },
  { value: 'incident', label: 'Incident Report' },
  { value: 'project', label: 'Project Report' },
];

export const ACTIVITY_TYPES = [
  { value: 'field_work', label: 'Field Work' },
  { value: 'training', label: 'Training' },
  { value: 'meeting', label: 'Meeting' },
  { value: 'workshop', label: 'Workshop' },
  { value: 'assessment', label: 'Assessment' },
  { value: 'community', label: 'Community Engagement' },
  { value: 'other', label: 'Other' },
];

export const PAYMENT_TYPES = [
  { value: 'salary', label: 'Salary Payment' },
  { value: 'allowance', label: 'Allowance' },
  { value: 'activity', label: 'Activity Expense' },
  { value: 'reimbursement', label: 'Reimbursement' },
  { value: 'vendor', label: 'Vendor Payment' },
  { value: 'contractor', label: 'Contractor Payment' },
  { value: 'other', label: 'Other' },
];

export const VEHICLE_CATEGORIES = [
  { value: 'pool', label: 'Pool Vehicle' },
  { value: 'executive', label: 'Executive Vehicle' },
  { value: 'field', label: 'Field Vehicle' },
  { value: 'emergency', label: 'Emergency Vehicle' },
];

export const FUEL_TYPES = [
  { value: 'petrol', label: 'Petrol' },
  { value: 'diesel', label: 'Diesel' },
  { value: 'electric', label: 'Electric' },
  { value: 'hybrid', label: 'Hybrid' },
];

export const LEAVE_TYPES = [
  { value: 'annual', label: 'Annual Leave' },
  { value: 'sick', label: 'Sick Leave' },
  { value: 'maternity', label: 'Maternity Leave' },
  { value: 'paternity', label: 'Paternity Leave' },
  { value: 'compassionate', label: 'Compassionate Leave' },
  { value: 'study', label: 'Study Leave' },
  { value: 'unpaid', label: 'Unpaid Leave' },
];

export const EMPLOYMENT_STATUS = [
  { value: 'active', label: 'Active', color: 'success' },
  { value: 'probation', label: 'Probation', color: 'warning' },
  { value: 'suspended', label: 'Suspended', color: 'danger' },
  { value: 'terminated', label: 'Terminated', color: 'secondary' },
  { value: 'resigned', label: 'Resigned', color: 'secondary' },
  { value: 'retired', label: 'Retired', color: 'info' },
];

export const PRIORITY_LEVELS = [
  { value: 'low', label: 'Low', color: 'info' },
  { value: 'medium', label: 'Medium', color: 'warning' },
  { value: 'high', label: 'High', color: 'danger' },
  { value: 'urgent', label: 'Urgent', color: 'dark' },
];

export const APPROVAL_STATUS_MAP = {
  draft: { label: 'Draft', color: 'secondary' },
  submitted: { label: 'Submitted', color: 'info' },
  supervisor_review: { label: 'Supervisor Review', color: 'warning' },
  supervisor_rejected: { label: 'Supervisor Rejected', color: 'danger' },
  finance_review: { label: 'Finance Review', color: 'warning' },
  finance_rejected: { label: 'Finance Rejected', color: 'danger' },
  director_review: { label: 'Director Review', color: 'warning' },
  director_rejected: { label: 'Director Rejected', color: 'danger' },
  ceo_approval: { label: 'CEO Approval', color: 'warning' },
  ceo_rejected: { label: 'CEO Rejected', color: 'danger' },
  approved: { label: 'Approved', color: 'success' },
  execution: { label: 'In Execution', color: 'primary' },
  completed: { label: 'Completed', color: 'success' },
  archived: { label: 'Archived', color: 'secondary' },
  cancelled: { label: 'Cancelled', color: 'secondary' },
  pending: { label: 'Pending', color: 'warning' },
  processing: { label: 'Processing', color: 'info' },
};

export const MAP_CONFIG = {
  defaultCenter: [-1.9441, 30.0619], // Kigali, Rwanda
  defaultZoom: 13,
  geoFenceRadius: 200,
  tileUrl: 'https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png',
  attribution: '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a>',
};

export const PAGINATION = {
  defaultPageSize: 20,
  pageSizeOptions: [10, 20, 50, 100],
};

export const FILE_UPLOAD = {
  maxSize: 10 * 1024 * 1024, // 10MB
  allowedTypes: [
    'application/pdf',
    'application/msword',
    'application/vnd.openxmlformats-officedocument.wordprocessingml.document',
    'image/jpeg',
    'image/png',
    'application/vnd.ms-excel',
    'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
  ],
  allowedExtensions: ['.pdf', '.doc', '.docx', '.jpg', '.jpeg', '.png', '.xls', '.xlsx'],
};
