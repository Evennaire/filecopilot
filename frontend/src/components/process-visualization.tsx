// @/elements/process-visualization.js

import * as React from "react";
import { useState } from "react";


import { Button } from "@/components/ui/button"
import { Badge } from "@/components/ui/badge"

import {
    Card,
    CardContent,
    CardFooter,
    CardDescription,
    CardHeader,
    CardTitle,
} from "@/components/ui/card"

//自定义组件
import ProcessTitle from "@/components/process-title"
import FinishedDownload from "@/components/process-finish"
import TaskBox from "@/components/task-box";

//icons
import { CaretUpIcon } from "@radix-ui/react-icons"
import { PauseIcon } from "@radix-ui/react-icons"
import { PlayIcon } from "@radix-ui/react-icons"



function QueryCompleted({ invoice, handleTableCellClick}) {

    
    const [showProcessTitle, setShowProcessTitle] = useState(false);
    const [iconRotation, setIconRotation] = useState(0); // State to manage rotation of CaretUpIcon


    const handleToggleProcessTitle = () => {
        setShowProcessTitle(prevState => !prevState);
        setIconRotation(prevRotation => prevRotation + 180); // Rotate the icon by 180 degrees

    };

 


    return (
        <Card className='process-visualization gap-3' style={{ marginTop: '10px', padding: '10px', border: '1px solid #CBD5E1', backgroundColor: '#FFFFFF', color: "#334155", boxShadow: '0 0 0 0' }}>
            <div>
                <button onClick={handleToggleProcessTitle}>
                    <CaretUpIcon className="h-4 w-8" />
                </button>
                {showProcessTitle && (
                    <div>
                        <div className='process-part gap-3'>
                            <ProcessTitle variant="Variant1" />
                            <ProcessTitle variant="Variant2" />
                            <ProcessTitle variant="Variant3" />
                        </div>
                    </div>

                )}
            </div>
            <div className='flex-box gap-4 px-4' style={{display:'flex', flexDirection: 'column', gap:'.6rem',marginBottom:'10px'}}>
                <ProcessTitle variant="Variant4" />
                <p>
                Here is your result.
                </p>
                    <TaskBox
                    key={invoice.invoice}
                    invoice={invoice}
                    onItemClick={handleTableCellClick}
                  />
                  
                <p>
                Do you want to save it in your task?
                </p>
                <div className="flex gap-3">
                    <Button variant="outline" style={{cursor:'pointer', height:'30px'}}>Delete</Button>
                    <Button variant="default" style={{cursor:'pointer', height:'30px'}}>Yes</Button>
                </div>
                
            </div>
            

        </Card>
    );
}

export default QueryCompleted;
