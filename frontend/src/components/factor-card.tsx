import React from 'react'
import { Badge } from "@/components/ui/badge"

import {
    Card,
    CardContent,
    CardFooter,
    CardDescription,
    CardHeader,
    CardTitle,
} from "@/components/ui/card"

import {
    Dialog,
    DialogContent,
    DialogDescription,
    DialogHeader,
    DialogFooter,
    DialogTitle,
    DialogTrigger,
} from "@/components/ui/dialog"

import { truncateValue } from "@/components/utils"
import SourceDialog from '@/components/source-dialog'

interface FactorCardProps {
    title: string;
    factor: any; // 可能想为这个类型提供更具体的定义
}

const FactorCard: React.FC<FactorCardProps> = ({ title, factor }) => {
    if (!factor) return null;

    return (
        <Card key={title} style={{ margin: '5px', padding: '12px 20px', maxWidth: '300px', alignItems: 'center', display:'flex'}}>
            <div style={{width: '70%'}}>
                <span style={{fontSize: '90%'}}><b>
                    {title}:&nbsp;
                    <u>{truncateValue(factor.para.value, 5, 3)}</u>
                </b></span>

                <small className="block text-gray-500">
                    {Object.values(factor.para.keys).join(' · ')}
                    {/* { Object.entries(factor.para.keys).map(([label, value]: [string, string], index: number) => (
                        // <Badge variant="outline" style={{ backgroundColor: '#dddddd', margin: '3px' }} className="text-xs" key={index}>{ value }</Badge>
                        <span>&nbsp;<u>{ value }</u>&nbsp;</span>
                    ))} */}
                </small>
            </div>
            <div style={{width: '30%', justifyContent: 'flex-end',  alignContent: 'left', display:'flex'}}>
            <SourceDialog src={factor.src}/>
            </div>
        </Card>
    );
};

export default FactorCard;