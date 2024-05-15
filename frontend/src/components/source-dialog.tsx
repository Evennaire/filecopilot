import React from 'react';

import { Badge } from "@/components/ui/badge"
import {
    Dialog,
    DialogContent,
    DialogDescription,
    DialogHeader,
    DialogFooter,
    DialogTitle,
    DialogTrigger,
} from "@/components/ui/dialog"


import ExcelReader from "@/components/excel-reader"
import { SrcInfo } from './utils';

const SourceDialog = ({ src }: { src: SrcInfo }) => {
    if (!src) return null;

    return (
        <Dialog>
            <DialogTrigger>
                {/* <Badge variant="outline" style={{ backgroundColor: 'white' }}>查看详情</Badge> */}
                <Badge variant="outline" className="link-badge" style={{ margin: '0px'}}>查看来源</Badge>
            </DialogTrigger>
            <DialogContent style={{ maxWidth: '640px', maxHeight: '500px' }}>
                <DialogHeader>
                    <DialogTitle>关联数据来源：{src.src_file_name}</DialogTitle>
                </DialogHeader>
                <ExcelReader
                    initialFilename={src.src_file_name}
                    initialSrcInfo={src}
                    pageHeight={480}
                    pageWidth={600}
                    previewMode={true}
                />
            </DialogContent>
        </Dialog>
    );
};

export default SourceDialog;