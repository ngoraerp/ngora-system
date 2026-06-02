// NGORA System Helper Functions

import { format, parseISO, differenceInDays, differenceInMinutes } from 'date-fns';

export const formatDate = (date, formatStr = 'MMM dd, yyyy') => {
  if (!date) return '-';
  try {
    return format(parseISO(date), formatStr);
  } catch {
    return date;
  }
};

export const formatDateTime = (date) => {
  if (!date) return '-';
  try {
    return format(parseISO(date), 'MMM dd, yyyy HH:mm');
  } catch {
    return date;
  }
};

export const formatCurrency = (amount, currency = 'RWF') => {
  if (amount === null || amount === undefined) return '-';
  return `${currency} ${Number(amount).toLocaleString('en-US', {
    minimumFractionDigits: 2,
    maximumFractionDigits: 2,
  })}`;
};

export const formatNumber = (num) => {
  if (num === null || num === undefined) return '-';
  return Number(num).toLocaleString('en-US');
};

export const getStatusBadge = (status) => {
  const statusMap = {
    active: 'success',
    approved: 'success',
    completed: 'success',
    in_office: 'success',
    present: 'success',
    draft: 'secondary',
    pending: 'warning',
    submitted: 'info',
    review: 'warning',
    rejected: 'danger',
    cancelled: 'secondary',
    terminated: 'secondary',
    suspended: 'danger',
    in_use: 'primary',
    available: 'success',
    maintenance: 'warning',
    out_of_service: 'danger',
  };
  return statusMap[status?.toLowerCase()] || 'secondary';
};

export const truncateText = (text, maxLength = 50) => {
  if (!text) return '-';
  if (text.length <= maxLength) return text;
  return `${text.substring(0, maxLength)}...`;
};

export const calculateDaysBetween = (startDate, endDate) => {
  if (!startDate || !endDate) return 0;
  try {
    return differenceInDays(parseISO(endDate), parseISO(startDate)) + 1;
  } catch {
    return 0;
  }
};

export const calculateMinutesLate = (checkInTime, scheduledTime) => {
  if (!checkInTime || !scheduledTime) return 0;
  try {
    return differenceInMinutes(parseISO(checkInTime), parseISO(scheduledTime));
  } catch {
    return 0;
  }
};

export const generateRandomId = () => {
  return Math.random().toString(36).substring(2, 15);
};

export const debounce = (func, wait) => {
  let timeout;
  return function executedFunction(...args) {
    const later = () => {
      clearTimeout(timeout);
      func(...args);
    };
    clearTimeout(timeout);
    timeout = setTimeout(later, wait);
  };
};

export const validateEmail = (email) => {
  const re = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
  return re.test(email);
};

export const validatePhone = (phone) => {
  const re = /^[+]?[\d\s-]{8,}$/;
  return re.test(phone);
};

export const getInitials = (name) => {
  if (!name) return '?';
  return name
    .split(' ')
    .map(n => n[0])
    .join('')
    .toUpperCase()
    .substring(0, 2);
};

export const downloadFile = (blob, filename) => {
  const url = window.URL.createObjectURL(blob);
  const a = document.createElement('a');
  a.style.display = 'none';
  a.href = url;
  a.download = filename;
  document.body.appendChild(a);
  a.click();
  window.URL.revokeObjectURL(url);
  document.body.removeChild(a);
};

export const parseQueryParams = (search) => {
  const params = new URLSearchParams(search);
  const result = {};
  for (const [key, value] of params) {
    result[key] = value;
  }
  return result;
};

export const buildQueryString = (params) => {
  const query = new URLSearchParams();
  Object.entries(params).forEach(([key, value]) => {
    if (value !== undefined && value !== null && value !== '') {
      query.append(key, value);
    }
  });
  return query.toString();
};

export const groupBy = (array, key) => {
  return array.reduce((result, item) => {
    const group = item[key];
    result[group] = result[group] || [];
    result[group].push(item);
    return result;
  }, {});
};

export const sortBy = (array, key, order = 'asc') => {
  return [...array].sort((a, b) => {
    const aVal = a[key];
    const bVal = b[key];
    if (aVal < bVal) return order === 'asc' ? -1 : 1;
    if (aVal > bVal) return order === 'asc' ? 1 : -1;
    return 0;
  });
};

export const filterBy = (array, key, value) => {
  return array.filter(item => {
    const itemValue = String(item[key]).toLowerCase();
    return itemValue.includes(String(value).toLowerCase());
  });
};

export const calculatePercentage = (value, total) => {
  if (!total) return 0;
  return Math.round((value / total) * 100);
};

export const isWeekend = (date) => {
  const day = new Date(date).getDay();
  return day === 0 || day === 6;
};

export const isHoliday = (date, holidays = []) => {
  const dateStr = format(parseISO(date), 'yyyy-MM-dd');
  return holidays.includes(dateStr);
};

export const getWorkingDays = (startDate, endDate, holidays = []) => {
  let count = 0;
  const current = new Date(startDate);
  const end = new Date(endDate);

  while (current <= end) {
    if (!isWeekend(current) && !isHoliday(current, holidays)) {
      count++;
    }
    current.setDate(current.getDate() + 1);
  }

  return count;
};
