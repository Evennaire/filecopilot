import React from 'react';
import { useState } from 'react';
import { Badge } from "@/components/ui/badge"

const TaskBox = ({ invoice, onItemClick }) => {
  const style = {
    container: {
      display: 'flex',
      borderRadius: '0.375rem', // equivalent to 'rounded-md'
      border: '1px solid #CBD5E1',
      padding: '6px',
      backgroundColor: '#F1F5F9',
      justifyContent: 'space-between', // fixed typo in 'justify-between'
      //boxShadow: '0 1px 2px 0 rgba(0, 0, 0, 0.05)', 
      // equivalent to 'shadow-sm'
      fontSize: '0.875rem', // equivalent to 'text-sm'
      boxShadow: '0 2px 4px rgba(0,0,0,0.1)',
    },
    invoiceNumber: {
      fontWeight: '500', // equivalent to 'font-medium'
      width: '350px',
      
      overflow: 'hidden',
    },

    auditBadge: {
      cursor: 'pointer',
      backgroundColor: '#ffffff',
      fontWeight: '500', // equivalent to 'font-medium'
    },
  };

  

  const handleAuditClick = () => {
    
    const data = {
      invoice: invoice.invoice,
      auditCount: '1'
    };


    const jsonData = JSON.stringify(data);

    console.log(jsonData);
  };

  return (
    <div className="invoice-item" style={style.container} key={invoice.invoice}>
      <div style={style.invoiceNumber}>{invoice.invoice}</div>
      <div>
        <Badge
          variant="outline"
          onClick={() => {
            onItemClick(invoice);
            handleAuditClick();
          }}
          style={style.auditBadge}
        >
          复核
        </Badge>
      </div>
    </div>
  );
};

export default TaskBox;
