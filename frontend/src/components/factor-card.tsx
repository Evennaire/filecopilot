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
        <Card key={title} style={{ margin: '5px', padding: '10px',  maxWidth: '340px' }}>
            <span>{title}:</span>
            <small className="block text-gray-500">
                Value: <b>{truncateValue(factor.para.value, 5, 3)}</b>
            </small>

            <small className="block text-gray-500">
                Labels: &nbsp;
                {Object.values(factor.para.keys).join(' · ')}
                {/* { Object.entries(factor.para.keys).map(([label, value]: [string, string], index: number) => (
                    // <Badge variant="outline" style={{ backgroundColor: '#dddddd', margin: '3px' }} className="text-xs" key={index}>{ value }</Badge>
                    <span>&nbsp;<u>{ value }</u>&nbsp;</span>
                ))} */}
            </small>
            <SourceDialog src={factor.src} />
        </Card>
    );
};

export default FactorCard;