import React from 'react';

const PageHeader = ({ title, actions }) => {
  return (
    <div className="page-header">
      <h1 className="page-title">{title}</h1>
      {actions && <div className="page-actions">{actions}</div>}
    </div>
  );
};

export default PageHeader;
