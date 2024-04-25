import React from 'react';
import { useState } from 'react';
import { Badge } from "@/components/ui/badge"
import { Button } from "@/components/ui/button"
import { Progress } from "@/components/ui/progress"
import { CardContent, CardDescription } from './ui/card';
import { Alert, AlertDescription, AlertTitle } from "@/components/ui/alert"
import { RocketIcon } from "@radix-ui/react-icons"
import { Cross1Icon } from "@radix-ui/react-icons";

const ParsingTaskBox = ({ index, progressInfo, progressValue }) => {
  const style = {
    container: {
      display: "flex",
      borderRadius: '0.375rem', // equivalent to 'rounded-md'
      border: '1px solid #CBD5E1',
      padding: '6px',
      backgroundColor: '#F1F5F9',
      justifyContent: 'space-between', // fixed typo in 'justify-between'
      boxShadow: '0 1px 2px 0 rgba(0, 0, 0, 0.05)', 
      // equivalent to 'shadow-sm'
      fontSize: '0.875rem', // equivalent to 'text-sm'
      boxShadow: '0 2px 4px rgba(0,0,0,0.1)',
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
    <Alert key={index} style={{marginBottom:'8px'}}>
      <RocketIcon className="h-4 w-4" />
      <AlertTitle>文件上传</AlertTitle>
      <AlertDescription>
      {progressInfo} <Progress value={progressValue} style={{height:'10px',marginTop:'6px'}}/>
      </AlertDescription>
      
      <Button style={{display:progressValue === '100' ? 'block' : 'none'}}>确认</Button>
        
    </Alert>
    
  );
};
{/* <div className="invoice-item" style={style.container} key={index}>
      <div style={style.invoiceNumber}>{progressInfo}</div>
        <Progress value={progressValue} style={{width:'10%'}}/>
    </div> */}

export default ParsingTaskBox;
