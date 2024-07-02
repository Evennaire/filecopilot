
import * as React from "react";
import { useState } from "react";

import {
    Card,
    CardContent,
    CardFooter,
    CardDescription,
    CardHeader,
    CardTitle,
  } from "@/components/ui/card"
  import { Button } from "@/components/ui/button"
  import { Badge } from "@/components/ui/badge"
function FinishedDownload()
{
    return(
        <div className="gap-10">
        <p style={{ margin: '6px' }}>Here is your result.</p>
        <Card className="flex justify-between gap-2" style={{ margin: '6px', padding: '10px', borderRadius: '6px', backgroundColor: '#F1F5F9', border: '1px solid #CBD5E1' ,maxWidth:'220px' }}>
          <CardDescription>Today's report
          </CardDescription>
          <Badge variant="outline" className="justify-between" style={{ cursor: 'pointer' ,backgroundColor:'#ffffff' }}>download</Badge>
          <div className='flex gap-1'>
          </div>

        </Card>
        <p style={{ margin: '6px' }}>Do you want to save it in your task?</p>
        <div className="button-container flex gap-2 px-2 py-2" >
          <Button style={{ paddingTop: '3px', paddingBottom: '3px', border: '1px solid #E2E8F0', backgroundColor: '#FFFFFF', color: '#0F172A' }}>Cancel</Button>
          <Button style={{ paddingTop: '3px', paddingBottom: '3px' }}>Yes</Button>
        </div>
      </div>
    )
}

export default FinishedDownload;