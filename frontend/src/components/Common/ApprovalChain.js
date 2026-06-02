import React from 'react';
import { formatDate } from '../../utils/helpers';

const ApprovalChain = ({ steps }) => {
  const getStepStatus = (step) => {
    if (step.completed) return 'completed';
    if (step.active) return 'active';
    if (step.rejected) return 'rejected';
    return 'pending';
  };

  return (
    <div className="approval-chain">
      {steps.map((step, idx) => (
        <React.Fragment key={idx}>
          <div className={`approval-step ${getStepStatus(step)}`}>
            <div className="step-icon">
              {step.completed ? (
                <i className="fas fa-check"></i>
              ) : step.rejected ? (
                <i className="fas fa-times"></i>
              ) : (
                step.icon || <span>{idx + 1}</span>
              )}
            </div>
            <div className="step-label">{step.label}</div>
            {step.date && (
              <div className="step-date">{formatDate(step.date)}</div>
            )}
            {step.by && (
              <div className="step-date text-muted">{step.by}</div>
            )}
          </div>
          {idx < steps.length - 1 && (
            <div className={`approval-connector ${step.completed ? 'completed' : ''}`}></div>
          )}
        </React.Fragment>
      ))}
    </div>
  );
};

export default ApprovalChain;
