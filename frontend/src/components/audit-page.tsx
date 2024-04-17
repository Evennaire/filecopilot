// @/components/audit-page.js
import * as React from "react";
import { useState, useEffect } from "react";
//import datafile from "@/api/data.json";
import axios from "axios"

import {
  ColumnDef,
  flexRender,
  getCoreRowModel,
  getPaginationRowModel,
  useReactTable,
} from "@tanstack/react-table"

import {
  DropdownMenu,
  DropdownMenuContent,
  DropdownMenuItem,
  DropdownMenuLabel,
  DropdownMenuSeparator,
  DropdownMenuTrigger,
} from "@/components/ui/dropdown-menu"
import {
  Sheet,
  SheetContent,
  SheetDescription,
  SheetHeader,
  SheetTitle,
  SheetTrigger,
} from "@/components/ui/sheet"
import {
  Popover,
  PopoverContent,
  PopoverTrigger,
} from "@/components/ui/popover"


import { Toaster } from "@/components/ui/toaster"


import {
  Card,
  CardContent,
  CardFooter,
  CardDescription,
  CardHeader,
  CardTitle,
} from "@/components/ui/card"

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
import { set } from "date-fns";
/* 缺接口：【文件复核界面的数据】
内容有：
1. datafile:解析过/生成出的文件 
2. sourcefile:这个文件所对应的来源信息
目前都是下面这样的json格式 */
//   const datafile = {
//     "items": [
//         {
//             "name": "Item 1",
//             "paid": "Paid 1",
//             "method": "Method 1",
//             "amount": "$100.00"
//         },
//         {
//             "name": "Item 2",
//             "paid": "Paid 2",
//             "method": "Method 2",
//             "amount": "$200.00"
//         },
//         {
//           "name": "Item 2",
//           "paid": "Paid 2",
//           "method": "Method 2",
//           "amount": "$200.00"
//       },
//       {
//         "name": "Item 2",
//         "paid": "Paid 2",
//         "method": "Method 2",
//         "amount": "$200.00"
//     },
//     {
//       "name": "Item 2",
//       "paid": "Paid 2",
//       "method": "Method 2",
//       "amount": "$200.00"
//   },
//   {
//     "name": "Item 2",
//     "paid": "Paid 2",
//     "method": "Method 2",
//     "amount": "$200.00"
// },
// {
//   "name": "Item 2",
//   "paid": "Paid 2",
//   "method": "Method 2",
//   "amount": "$200.00"
// },
// {
//   "name": "Item 2",
//   "paid": "Paid 2",
//   "method": "Method 2",
//   "amount": "$200.00"
// },
// {
//   "name": "Item 2",
//   "paid": "Paid 2",
//   "method": "Method 2",
//   "amount": "$200.00"
// },

//     ]
// };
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

interface TableRow {
  row_label: string;
  row_data: (number | null)[];
  row_ids: number[];
}

interface TableData {
  subtable_title: string;
  headers: string[];
  data: TableRow[];
}


import { Space } from "lucide-react";

function AuditPage({ filename }: { filename: string }) {
  const baseURL = 'http://127.0.0.1:5000';

  const [tableData, setTableData] = useState<TableData[]>([]);

  useEffect(() => {
    // Load data from datafile
    // if (datafile && datafile.items) {
    //     setTableData(datafile.items);
    // }
    // 例子：获取表格核心数据
    axios.get(baseURL + '/getTableDataByFilename', {
      params: {
        filename: filename
      }
    })
      .catch(error => {
        if (axios.isAxiosError(error) && error.response && error.response.status === 404) {
          // 返回一个新的Promise，以便可以使用.then()处理它
          return axios.get(`${baseURL}/getTableDataByFilename`, {
            params: { filename: "LS" } // 使用默认 filename: "LS"
          });
        }
        // 如果不是404错误，或者你不希望在其他类型的错误后继续，则抛出错误让后续的.catch()处理
        return Promise.reject(error);
      })
      .then((response) => {
        const res = response.data['payload'];
        // console.log(res);
        setTableData(res);
      })
    // .finally(() => {
    // });
  }, []);

  const generateColumnLabel = (index: number): string => {
    const letters = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ';
    const base = letters.length;
    let label = '';

    while (index >= 0) {
      label = letters[index % base] + label;
      index = Math.floor(index / base) - 1;
    }

    return label;
  };


  const generateRowLabel = (index: number): string => {
    const letters = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ';
    const base = letters.length;
    let label = '';

    while (index >= 0) {
      label = letters[index % base] + label;
      index = Math.floor(index / base) - 1;
    }

    return label;
  };

  const [clicked, setClicked] = useState(false);

  const handleClick = () => {
    setClicked(!clicked);
    console.log("1");
  };

  const getContentSize = () => {
    const auditInfoElement = document.getElementById(`audit-info`);
    if (auditInfoElement) {
      const { width, height } = auditInfoElement.getBoundingClientRect();
      return { width: `${width}px`, height: `${height}px` };
    }
    return {};
  };

  



  return (
    <div className="audit-page justify-between items-center">
      <Card className="justify-between items-center" style={{border:'0px'}}>
        <CardHeader>
          <CardTitle>文件名：{filename}</CardTitle>
        </CardHeader>

        {tableData.map((table, tableIndex) => (
          <div key={tableIndex} style={{ marginBottom: '20px' }}>
            <h2><b>&emsp; 子表 {tableIndex + 1}: {table.subtable_title}</b></h2>
            <Table>
              <TableCaption>{table.subtable_title}</TableCaption>
              <TableHeader>
                <TableRow>
                  {/* <TableCell></TableCell> */} {/* 第一格留空 */}
                  {/* 映射列标题 */}
                  {Array.from(Array(table.headers.length+1).keys()).map((colIndex) => {
                    const label = generateColumnLabel(colIndex);
                    return (
                      <TableHead key={colIndex}>{label}</TableHead>
                    );
                  })}
                </TableRow>
              </TableHeader>

              <TableBody>
                
                <TableRow>
                  <TableHead>{table.subtable_title}</TableHead>
                  {table.headers.map((header, index) => (
                    <TableHead key={index}>{header}</TableHead>
                  ))}
                </TableRow>
              </TableBody>
              <TableBody>
                {table.data.map((row, idx) => (
                  <TableRow key={idx}>
                    <TableCell>{row.row_label}</TableCell>
                    {row.row_data.map((value, valueIdx) => (
                      <TableCell key={valueIdx}>
                        {/* <DropdownMenu>
                          <DropdownMenuTrigger
                          onClick={handleClick}
                          style={{ backgroundColor: clicked ? 'gray' : '#ffffff' }}
                          >{value !== null ? value : '-'}</DropdownMenuTrigger>
                          <DropdownMenuContent>
                            
                            <AuditInfo id={row.row_ids[valueIdx]} />
                          </DropdownMenuContent>
                        </DropdownMenu> */}
                        <Popover >
                          <PopoverTrigger>{value !== null ? value : '-'}</PopoverTrigger>
                          <PopoverContent style={{width:'340px',height:'400px'}}>
                          <AuditInfo id={row.row_ids[valueIdx]} />
                          </PopoverContent>
                        </Popover>


                      </TableCell>
                    ))}
                  </TableRow>
                ))}
              </TableBody>
            </Table>
          </div>
        ))}
        <Toaster />
      </Card>
    </div>
  );

  // 原来的静态表格
  //   return (
  //     <div>
  //     <div className="audit-page justify-between items-center">
  //           <Table>
  //             <TableCaption>这是一个例子列表,只有一行</TableCaption>
  //             <TableBody>
  //                     {tableData.map((item, index) => {
  //                        const sourceItem = sourcefile.items.find(source => source.name === item.name);
  //                       return(
  //                         <TableRow key={index}>
  //                             <TableCell>
  //                             <DropdownMenu>
  //                             <DropdownMenuTrigger className="font-medium">{item.name}</DropdownMenuTrigger>
  //                             <DropdownMenuContent>
  //                               <AuditInfo></AuditInfo>
  //                             </DropdownMenuContent>
  //                             </DropdownMenu>
  //                             </TableCell>
  //                             <TableCell>
  //                             <DropdownMenu>
  //                             <DropdownMenuTrigger>{item.paid}</DropdownMenuTrigger>
  //                             </DropdownMenu>
  //                             </TableCell>
  //                             <TableCell>
  //                             <DropdownMenu>
  //                             <DropdownMenuTrigger>{item.method}</DropdownMenuTrigger>
  //                             </DropdownMenu>
  //                             </TableCell>
  //                             <TableCell>
  //                             <DropdownMenu>
  //                             <DropdownMenuTrigger>{item.amount}</DropdownMenuTrigger>
  //                             </DropdownMenu>

  //                             </TableCell>
  //                         </TableRow>
  //                     )}
  //                     )}
  //                 </TableBody>

  //           </Table>
  //     </div>
  //     </div>

  //   );
}

export default AuditPage;
