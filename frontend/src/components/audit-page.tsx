// @/components/audit-page.js
import * as React from "react";
import { useState, useEffect } from "react";
//import datafile from "@/api/data.json";

import {
    DropdownMenu,
    DropdownMenuContent,
    DropdownMenuItem,
    DropdownMenuLabel,
    DropdownMenuSeparator,
    DropdownMenuTrigger,
  } from "@/components/ui/dropdown-menu"
  import { Toaster } from "@/components/ui/toaster"
  


import {
    Table,
    TableBody,
    TableCaption,
    TableCell,
    TableHead,
    TableHeader,
    TableRow,
  } from "@/components/ui/table"
import AuditInfo from "@/components/audit-info"
/* 缺接口：【文件复核界面的数据】
内容有：
1. datafile:解析过/生成出的文件 
2. sourcefile:这个文件所对应的来源信息
目前都是下面这样的json格式 */
  const datafile = {
    "items": [
        {
            "name": "Item 1",
            "paid": "Paid 1",
            "method": "Method 1",
            "amount": "$100.00"
        },
        {
            "name": "Item 2",
            "paid": "Paid 2",
            "method": "Method 2",
            "amount": "$200.00"
        },
        {
          "name": "Item 2",
          "paid": "Paid 2",
          "method": "Method 2",
          "amount": "$200.00"
      },
      {
        "name": "Item 2",
        "paid": "Paid 2",
        "method": "Method 2",
        "amount": "$200.00"
    },
    {
      "name": "Item 2",
      "paid": "Paid 2",
      "method": "Method 2",
      "amount": "$200.00"
  },
  {
    "name": "Item 2",
    "paid": "Paid 2",
    "method": "Method 2",
    "amount": "$200.00"
},
{
  "name": "Item 2",
  "paid": "Paid 2",
  "method": "Method 2",
  "amount": "$200.00"
},
{
  "name": "Item 2",
  "paid": "Paid 2",
  "method": "Method 2",
  "amount": "$200.00"
},
{
  "name": "Item 2",
  "paid": "Paid 2",
  "method": "Method 2",
  "amount": "$200.00"
},
        
    ]
};
const sourcefile = {
  "items": [
      {
          "name": "Item 1",
          "source": "Source 1"
      },
      {
          "name": "Item 2",
          "source": "Source 2"
      },
      // 其他数据...
  ]
};


  
function AuditPage() {

  const [tableData, setTableData] = useState([]);

    useEffect(() => {
        // Load data from datafile
        if (datafile && datafile.items) {
            setTableData(datafile.items);
        }
    }, []);

    


  return (
    <div>
    <div className="audit-page justify-between items-center">
          <Table>
            <TableCaption>这是一个例子列表,只有一行</TableCaption>
            <TableBody>
                    {tableData.map((item, index) => {
                       const sourceItem = sourcefile.items.find(source => source.name === item.name);
                      return(
                        <TableRow key={index}>
                            <TableCell>
                            <DropdownMenu>
                            <DropdownMenuTrigger className="font-medium">{item.name}</DropdownMenuTrigger>
                            <DropdownMenuContent>
                              <AuditInfo></AuditInfo>
                            </DropdownMenuContent>
                            </DropdownMenu>
                            </TableCell>
                            <TableCell>
                            <DropdownMenu>
                            <DropdownMenuTrigger>{item.paid}</DropdownMenuTrigger>
                            </DropdownMenu>
                            </TableCell>
                            <TableCell>
                            <DropdownMenu>
                            <DropdownMenuTrigger>{item.method}</DropdownMenuTrigger>
                            </DropdownMenu>
                            </TableCell>
                            <TableCell>
                            <DropdownMenu>
                            <DropdownMenuTrigger>{item.amount}</DropdownMenuTrigger>
                            </DropdownMenu>

                            </TableCell>
                        </TableRow>
                    )}
                    )}
                </TableBody>

          </Table>
    </div>
    </div>

  );
}

export default AuditPage;
