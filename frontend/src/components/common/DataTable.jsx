import React from 'react';

const DataTable = ({ columns, data, onEdit, onDelete, loading }) => {
  if (loading) return <p>Loading data...</p>;
  if (!data || data.length === 0) return <p className="empty-msg">No data available.</p>;

  return (
    <div className="table-container">
      <table className="data-table">
        <thead>
          <tr>
            {columns.map((col) => (
              <th key={col.key}>{col.label}</th>
            ))}
            {(onEdit || onDelete) && <th>Actions</th>}
          </tr>
        </thead>
        <tbody>
          {data.map((row, index) => (
            <tr key={row.id || index}>
              {columns.map((col) => (
                <td key={col.key}>
                  {col.render ? col.render(row[col.key], row) : row[col.key]}
                </td>
              ))}
              {(onEdit || onDelete) && (
                <td className="actions-cell">
                  {onEdit && <button className="btn btn-edit" onClick={() => onEdit(row)}>Edit</button>}
                  {onDelete && <button className="btn btn-delete" onClick={() => onDelete(row.id)}>Delete</button>}
                </td>
              )}
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
};

export default DataTable;
