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

import ProcessTitle from "@/components/process-title"
import FinishedDownload from "@/components/process-finish"

import { CaretUpIcon } from "@radix-ui/react-icons"
import { PauseIcon } from "@radix-ui/react-icons"
import { ResumeIcon } from "@radix-ui/react-icons"

function Query1( {variant} ) {
    const variants = {
        Variant1: { stage: <ProcessTitle variant="Variant5" /> },
        Variant2: { stage: <ProcessTitle variant="Variant6" /> },
        Variant3: { stage: <ProcessTitle variant="Variant7" /> },
        Variant4: { stage: <ProcessTitle variant="Variant8" /> }
      };
      const { stage } = variants[variant];

    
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
            <div className='flex justify-between items-center'>
            <div className='process-part flex gap-2'>
                {stage}
            </div>
            <ResumeIcon className="h-4 w-8" style={{cursor:'pointer'}} />
            </div>
            

        </Card>
    );
}

export default Query1;

