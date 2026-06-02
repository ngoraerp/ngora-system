import React, { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import { Card, Button, Badge } from 'react-bootstrap';
import { financeAPI } from '../../services/finance';
import DataTable from '../Common/DataTable';
import StatusBadge from '../Common/StatusBadge';
import { useAuth } from '../../context/AuthContext';
import { formatDate, formatCurrency, getStatusBadge } from '../../utils/helpers';

const PaymentList = () => {
  const { hasRole } = useAuth();
  const [payments, setPayments] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchPayments();
  }, []);

  const fetchPayments = async () => {
    setLoading(true);
    try {
      const response = await financeAPI.getPayments();
      setPayments(response.data.results || response.data);
    } catch (error) {
      console.error('Failed to fetch payments:', error);
    } finally {
      setLoading(false);
    }
  };

  const columns = [
    { header: 'Payment #', accessor: 'payment_number', width: '120px' },
    { header: 'Title', accessor: 'title' },
    { header: 'Type', accessor: 'payment_type_display' },
    { header: 'Amount', accessor: 'amount', cell: (val) => formatCurrency(val, 'RWF') },
    { header: 'Employee', accessor: 'employee_name' },
    { header: 'Status', accessor: 'status', cell: (val) => <StatusBadge status={val} size="sm" /> },
    { header: 'Requested', accessor: 'requested_at', type: 'datetime' },
  ];

  return (
    <div>
      <div className="d-flex justify-content-between align-items-center mb-4">
        <div>
          <h4 className="mb-1">Payments</h4>
          <p className="text-muted mb-0">Payment processing and tracking</p>
        </div>
        <Link to="/payments/new" className="btn btn-primary">
          <i className="fas fa-plus me-2"></i>New Payment
        </Link>
      </div>

      <Card>
        <Card.Body>
          <DataTable
            data={payments}
            columns={columns}
            loading={loading}
            filters={[
              {
                key: 'status',
                label: 'Status',
                options: [
                  { value: 'pending', label: 'Pending' },
                  { value: 'finance_review', label: 'Finance Review' },
                  { value: 'approved', label: 'Approved' },
                  { value: 'processing', label: 'Processing' },
                  { value: 'completed', label: 'Completed' },
                ]
              },
              {
                key: 'payment_type',
                label: 'Type',
                options: [
                  { value: 'salary', label: 'Salary' },
                  { value: 'allowance', label: 'Allowance' },
                  { value: 'reimbursement', label: 'Reimbursement' },
                  { value: 'vendor', label: 'Vendor' },
                ]
              }
            ]}
          />
        </Card.Body>
      </Card>
    </div>
  );
};

export default PaymentList;
