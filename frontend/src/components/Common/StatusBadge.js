import React from 'react';
import { APPROVAL_STATUS_MAP } from '../../utils/constants';

const StatusBadge = ({ status, size = 'md' }) => {
  const config = APPROVAL_STATUS_MAP[status?.toLowerCase()] || { 
    label: status || 'Unknown', 
    color: 'secondary' 
  };

  const sizeClasses = {
    sm: 'px-2 py-1',
    md: 'px-3 py-2',
    lg: 'px-4 py-2'
  };

  return (
    <span className={`badge bg-${config.color} ${sizeClasses[size]} fw-medium`}>
      {config.label}
    </span>
  );
};

export default StatusBadge;
