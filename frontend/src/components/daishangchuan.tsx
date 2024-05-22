import React from 'react';
import { Badge } from "@/components/ui/badge";
import { Separator } from "@/components/ui/separator"
import fp from "@/components/pics/finish.png";

const Daishangchuan = ({ index, filename, filesize, progress }) => {
  const style = {
    container: {
      
      width:'60%',
      display: 'flex',
      /* borderRadius: '0.375rem',  */
      /* border: '1px solid #CBD5E1', */
      
      /* borderLeft:'2px solid #146ff9', */
      borderLeft:'2px solid #5bb55d',
      padding: '6px',
      backgroundColor: '#ffffff',
      justifyContent: 'space-between',
      fontSize: '0.875rem', 
      /* boxShadow: '0 2px 4px rgba(0,0,0,0.1)', */
    },
    invoiceNumber: {
      fontWeight: '500', 
      width: '350px',
      overflow: 'hidden',
      whiteSpace: 'nowrap',
      textOverflow: 'ellipsis', 
      display: 'block',
    },
    auditBadge: {
      color: "#CBD5E1",
      border: "0px",
      backgroundColor: '#ffffff',
      fontWeight: '500', // equivalent to 'font-medium'
    },
    progressBar: {
      width: '100px',
      height: '10px',
      backgroundColor: '#E2E8F0',
      borderRadius: '5px',
      overflow: 'hidden',
    },
    progressFill: {
      height: '100%',
      backgroundColor: '#4299E1',
      width: `${progress}%`,
    },
    finishImage: {
      width: '20px',
      height: '20px',
    },
  };

  return (
    <div className="invoice-item mb-2" style={style.container} key={index}>
      <div style={style.invoiceNumber}>{filename}</div>
      <div>
        {progress > 0 && progress < 100 ? (
          <div style={style.progressBar}>
            <div style={style.progressFill}></div>
          </div>
        ) : progress >= 100 ? (
          <img src={fp} alt="Finished" style={style.finishImage} />
        ) : (
          <Badge variant="outline" style={style.auditBadge}>
            {filesize}bytes
          </Badge>
        )}
        
      </div>
      
    </div>
  );
};

export default Daishangchuan;
