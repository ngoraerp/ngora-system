import React, { useState, useMemo } from 'react';
import { formatDate, formatCurrency, truncateText, getStatusBadge } from '../../utils/helpers';

const DataTable = ({ 
  data, 
  columns, 
  loading = false,
  pagination = true,
  pageSize = 20,
  onRowClick,
  actions,
  searchable = true,
  sortable = true,
  filters = []
}) => {
  const [currentPage, setCurrentPage] = useState(1);
  const [searchTerm, setSearchTerm] = useState('');
  const [sortConfig, setSortConfig] = useState({ key: null, direction: 'asc' });
  const [activeFilters, setActiveFilters] = useState({});

  const filteredData = useMemo(() => {
    let result = [...data];

    // Apply search
    if (searchTerm && searchable) {
      result = result.filter(row =>
        columns.some(col => {
          const value = getNestedValue(row, col.accessor);
          return String(value).toLowerCase().includes(searchTerm.toLowerCase());
        })
      );
    }

    // Apply filters
    Object.entries(activeFilters).forEach(([key, value]) => {
      if (value) {
        result = result.filter(row => getNestedValue(row, key) === value);
      }
    });

    // Apply sorting
    if (sortConfig.key && sortable) {
      result.sort((a, b) => {
        const aVal = getNestedValue(a, sortConfig.key);
        const bVal = getNestedValue(b, sortConfig.key);

        if (aVal < bVal) return sortConfig.direction === 'asc' ? -1 : 1;
        if (aVal > bVal) return sortConfig.direction === 'asc' ? 1 : -1;
        return 0;
      });
    }

    return result;
  }, [data, searchTerm, activeFilters, sortConfig, searchable, sortable, columns]);

  const paginatedData = useMemo(() => {
    if (!pagination) return filteredData;
    const start = (currentPage - 1) * pageSize;
    return filteredData.slice(start, start + pageSize);
  }, [filteredData, currentPage, pageSize, pagination]);

  const totalPages = Math.ceil(filteredData.length / pageSize);

  const getNestedValue = (obj, path) => {
    return path.split('.').reduce((acc, part) => acc?.[part], obj);
  };

  const handleSort = (key) => {
    if (!sortable) return;
    setSortConfig(prev => ({
      key,
      direction: prev.key === key && prev.direction === 'asc' ? 'desc' : 'asc'
    }));
  };

  const renderCell = (row, column) => {
    const value = getNestedValue(row, column.accessor);

    if (column.cell) {
      return column.cell(value, row);
    }

    switch (column.type) {
      case 'date':
        return formatDate(value);
      case 'datetime':
        return formatDate(value, 'MMM dd, yyyy HH:mm');
      case 'currency':
        return formatCurrency(value, column.currency);
      case 'number':
        return value?.toLocaleString();
      case 'status':
        return <span className={`badge bg-${getStatusBadge(value)}`}>{value}</span>;
      case 'boolean':
        return value ? 
          <i className="fas fa-check-circle text-success"></i> : 
          <i className="fas fa-times-circle text-danger"></i>;
      default:
        return truncateText(value, column.maxLength);
    }
  };

  if (loading) {
    return (
      <div className="text-center py-5">
        <div className="loading-spinner mb-3" style={{ width: 40, height: 40 }}></div>
        <p className="text-muted">Loading data...</p>
      </div>
    );
  }

  return (
    <div className="data-table-wrapper">
      {/* Toolbar */}
      <div className="d-flex justify-content-between align-items-center mb-3 flex-wrap gap-2">
        {searchable && (
          <div className="input-group" style={{ maxWidth: 300 }}>
            <span className="input-group-text"><i className="fas fa-search"></i></span>
            <input
              type="text"
              className="form-control"
              placeholder="Search..."
              value={searchTerm}
              onChange={(e) => { setSearchTerm(e.target.value); setCurrentPage(1); }}
            />
          </div>
        )}

        {filters.length > 0 && (
          <div className="d-flex gap-2">
            {filters.map(filter => (
              <select
                key={filter.key}
                className="form-select form-select-sm"
                style={{ width: 'auto' }}
                value={activeFilters[filter.key] || ''}
                onChange={(e) => {
                  setActiveFilters(prev => ({ ...prev, [filter.key]: e.target.value || undefined }));
                  setCurrentPage(1);
                }}
              >
                <option value="">{filter.label}</option>
                {filter.options.map(opt => (
                  <option key={opt.value} value={opt.value}>{opt.label}</option>
                ))}
              </select>
            ))}
          </div>
        )}

        <span className="text-muted small">
          {filteredData.length} {filteredData.length === 1 ? 'record' : 'records'}
        </span>
      </div>

      {/* Table */}
      <div className="table-responsive">
        <table className="table data-table">
          <thead>
            <tr>
              {columns.map(column => (
                <th 
                  key={column.accessor}
                  style={{ width: column.width, cursor: sortable ? 'pointer' : 'default' }}
                  onClick={() => handleSort(column.accessor)}
                >
                  <div className="d-flex align-items-center gap-1">
                    {column.header}
                    {sortable && sortConfig.key === column.accessor && (
                      <i className={`fas fa-sort-${sortConfig.direction === 'asc' ? 'up' : 'down'} text-primary`}></i>
                    )}
                  </div>
                </th>
              ))}
              {actions && <th style={{ width: 100 }}>Actions</th>}
            </tr>
          </thead>
          <tbody>
            {paginatedData.length === 0 ? (
              <tr>
                <td colSpan={columns.length + (actions ? 1 : 0)} className="text-center py-4 text-muted">
                  <i className="fas fa-inbox fs-2 mb-2 d-block"></i>
                  No records found
                </td>
              </tr>
            ) : (
              paginatedData.map((row, idx) => (
                <tr 
                  key={idx} 
                  onClick={() => onRowClick?.(row)}
                  style={{ cursor: onRowClick ? 'pointer' : 'default' }}
                >
                  {columns.map(column => (
                    <td key={column.accessor}>{renderCell(row, column)}</td>
                  ))}
                  {actions && (
                    <td>
                      <div className="d-flex gap-1">
                        {actions(row)}
                      </div>
                    </td>
                  )}
                </tr>
              ))
            )}
          </tbody>
        </table>
      </div>

      {/* Pagination */}
      {pagination && totalPages > 1 && (
        <div className="d-flex justify-content-between align-items-center mt-3">
          <span className="text-muted small">
            Page {currentPage} of {totalPages}
          </span>
          <nav>
            <ul className="pagination pagination-sm mb-0">
              <li className={`page-item ${currentPage === 1 ? 'disabled' : ''}`}>
                <button className="page-link" onClick={() => setCurrentPage(p => Math.max(1, p - 1))}>
                  <i className="fas fa-chevron-left"></i>
                </button>
              </li>
              {Array.from({ length: Math.min(5, totalPages) }, (_, i) => {
                let page;
                if (totalPages <= 5) page = i + 1;
                else if (currentPage <= 3) page = i + 1;
                else if (currentPage >= totalPages - 2) page = totalPages - 4 + i;
                else page = currentPage - 2 + i;

                return (
                  <li key={page} className={`page-item ${currentPage === page ? 'active' : ''}`}>
                    <button className="page-link" onClick={() => setCurrentPage(page)}>{page}</button>
                  </li>
                );
              })}
              <li className={`page-item ${currentPage === totalPages ? 'disabled' : ''}`}>
                <button className="page-link" onClick={() => setCurrentPage(p => Math.min(totalPages, p + 1))}>
                  <i className="fas fa-chevron-right"></i>
                </button>
              </li>
            </ul>
          </nav>
        </div>
      )}
    </div>
  );
};

export default DataTable;
