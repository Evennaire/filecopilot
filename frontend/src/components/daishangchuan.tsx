import React from 'react';
import { useState } from 'react';
import { Badge } from "@/components/ui/badge"

const Daishangchuan = ({ index, filename,filesize }) => {
  const style = {
    container: {
      display: 'flex',
      borderRadius: '0.375rem', // equivalent to 'rounded-md'
      border: '1px solid #CBD5E1',
      padding: '6px',
      backgroundColor: '#ffffff',
      justifyContent: 'space-between', // fixed typo in 'justify-between'
      //boxShadow: '0 1px 2px 0 rgba(0, 0, 0, 0.05)', 
      // equivalent to 'shadow-sm'
      fontSize: '0.875rem', // equivalent to 'text-sm'
      boxShadow: '0 2px 4px rgba(0,0,0,0.1)',
    },
    invoiceNumber: {
      fontWeight: '500', // equivalent to 'font-medium'
      width: '350px',
      overflow: 'hidden'
    },
    auditBadge: {
        color:"#CBD5E1",
        border:"0px",
        backgroundColor: '#ffffff',
        fontWeight: '500', // equivalent to 'font-medium'
      },
  };


  return (
    <div className="invoice-item" style={style.container} key={index}>
      <div style={style.invoiceNumber}>{filename}</div>
      <div>
      {filesize} bytes
      <Badge
          variant="outline"
          style={style.auditBadge}
        >
           待上传
        </Badge>
        
      </div>
    </div>
  );
};

export default Daishangchuan;
