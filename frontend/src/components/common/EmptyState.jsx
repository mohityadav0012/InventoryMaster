import React from 'react';

const EmptyState = ({ message = 'No items found.', action }) => {
  return (
    <div className="empty-state">
      <p>{message}</p>
      {action && <div className="empty-state-action">{action}</div>}
    </div>
  );
};

export default EmptyState;
