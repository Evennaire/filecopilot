import React from 'react';
import { Badge } from "@/components/ui/badge"

const TaskBox = ({ invoice, onItemClick }) => {
  const style = {
    container: {
      display: 'flex',
      borderRadius: '0.375rem', // equivalent to 'rounded-md'
      border: '1px solid #666F8D',
      padding: '10px',
      backgroundColor: '#F1F5F9',
      justifyContent: 'space-between', // fixed typo in 'justify-between'
      boxShadow: '0 1px 2px 0 rgba(0, 0, 0, 0.05)', // equivalent to 'shadow-sm'
      fontSize: '0.875rem', // equivalent to 'text-sm'
    },
    invoiceNumber: {
      fontWeight: '500', // equivalent to 'font-medium'
      width: '300px',
    },
    auditBadge: {
      cursor: 'pointer',
      backgroundColor: '#ffffff',
      fontWeight: '500', // equivalent to 'font-medium'
    },
  };

  return (
    <div className="invoice-item" style={style.container} key={invoice.invoice}>
      <div style={style.invoiceNumber}>{invoice.invoice}</div>
      <div>
        <Badge
          variant="outline"
          onClick={() => onItemClick(invoice)}
          style={style.auditBadge}
        >
          audit
        </Badge>
      </div>
    </div>
  );
};

export default TaskBox;
