// import React, { useState, ChangeEvent } from 'react';
// import * as XLSX from 'xlsx';

// interface ExcelData {
//   headers: string[];
//   data: (string | null)[][];
//   merges: XLSX.Range[];
//   styles: { [cellRef: string]: React.CSSProperties };  // 存储样式的方式
// }

// const ExcelReader: React.FC = () => {
//   const [excelData, setExcelData] = useState<ExcelData>({ headers: [], data: [], merges: [], styles: {} });

//   const fileHandler = (event: ChangeEvent<HTMLInputElement>) => {
//     if (event.target.files) {
//       const file = event.target.files[0];
//       const reader = new FileReader();

//       reader.onload = (e: any) => {
//         const buffer = e.target.result;
//         const workbook = XLSX.read(buffer, { type: 'buffer', cellStyles: true });

//         const wsname = workbook.SheetNames[0];
//         const ws = workbook.Sheets[wsname];
//         const range = XLSX.utils.decode_range(ws['!ref']); // 使用 !ref 属性来获取数据范围
//         console.log(range);
//         console.log(ws);

//         const jsonOutput: any[][] = XLSX.utils.sheet_to_json(ws, { header: 1, raw: false, defval: null }) as any[][];
//         const styles: { [cellRef: string]: React.CSSProperties } = {};

//         // 遍历工作表的所有单元格，提取样式
//         for (let R = range.s.r; R <= range.e.r; ++R) {
//           for (let C = range.s.c; C <= range.e.c; ++C) {
//             const cellRef = XLSX.utils.encode_cell({ r: R, c: C });
//             const cell = ws[cellRef];
//             console.log(cellRef, cell);
//             if (cell && cell.s) {
//               styles[cellRef] = {
//                 backgroundColor: cell.s.fill?.fgColor?.rgb ? `#${cell.s.fill.fgColor.rgb.slice(2)}` : undefined,
//                 color: cell.s.font?.color?.rgb ? `#${cell.s.font.color.rgb.slice(2)}` : undefined,
//                 textAlign: cell.s.alignment?.horizontal,
//                 verticalAlign: cell.s.alignment?.vertical,
//                 borderBottom: cell.s.border?.bottom?.style ? '1px solid' : '',
//                 borderRight: cell.s.border?.right?.style ? '1px solid' : '',
//               };
//               console.log(cellRef, styles[cellRef]);
//             }
//           }
//         }

//         if (jsonOutput.length > 0) {
//           const headers: string[] = jsonOutput[0].map((cell: any) => String(cell));
//           const data: (string | null)[][] = jsonOutput.slice(1).map((row: any[]) => 
//             row.map((cell: any) => cell != null ? String(cell) : null)
//           );

//           setExcelData({
//             headers,
//             data,
//             merges: ws['!merges'] || [],
//             styles
//           });
//         }
//       };

//       reader.readAsArrayBuffer(file);
//     }
//   };

//   const applyMerges = (rowIndex: number, colIndex: number) => {
//     for (const merge of excelData.merges) {
//       if (merge.s.r <= rowIndex && merge.e.r >= rowIndex && merge.s.c <= colIndex && merge.e.c >= colIndex) {
//         if (merge.s.r === rowIndex && merge.s.c === colIndex) {
//           return {
//             rowSpan: merge.e.r - merge.s.r + 1,
//             colSpan: merge.e.c - merge.s.c + 1,
//           };
//         }
//         return { display: 'none', overflow: 'hidden' };
//       }
//     }
//     return {};
//   };

//   const getStyle = (rowIndex: number, colIndex: number) => {
//     const cellRef = XLSX.utils.encode_cell({ r: rowIndex, c: colIndex });
//     return excelData.styles[cellRef] || {};
//   };

//   return (
//     <div>
//       <input type="file" onChange={fileHandler} style={{ padding: "10px" }} />
//       {excelData.headers.length > 0 && (
//         <table border={1}>
//           <thead>
//             <tr>
//               {excelData.headers.map((header, index) => (
//                 <th key={index}>{header}</th>
//               ))}
//             </tr>
//           </thead>
//           <tbody>
//             {excelData.data.map((row, rowIndex) => (
//               <tr key={rowIndex}>
//                 {row.map((cell, colIndex) => {
//                   const mergeStyles = applyMerges(rowIndex, colIndex);
//                   const cellStyles = getStyle(rowIndex, colIndex);
//                   const style = { ...mergeStyles, ...cellStyles };
//                   return (
//                     <td key={colIndex} style={style}>{cell}</td>
//                   );
//                 })}
//               </tr>
//             ))}
//           </tbody>
//         </table>
//       )}
//     </div>
//   );
// };

// export default ExcelReader;

// import React, { useState, useEffect } from 'react';
// import axios from 'axios';
// import * as XLSX from 'xlsx';
// import config from './utils';

// interface ExcelData {
//   headers: string[];
//   data: (string | null)[][];
//   merges: XLSX.Range[];
//   styles: { [cellRef: string]: React.CSSProperties };
// }

// const ExcelReader: React.FC = () => {
//   const [excelData, setExcelData] = useState<ExcelData>({
//     headers: [],
//     data: [],
//     merges: [],
//     styles: {},
//   });

//   const { baseURL } = config;

//   useEffect(() => {
//     fetchExcelFile();
//   }, []);

//   const fetchExcelFile = async () => {
//     try {
//       // 请替换 'desired_filename.xlsx' 为实际想要获取的文件名
//       const response = await axios.get(`${baseURL}/getSrcFile`, {
//         responseType: 'blob', // 重要：直接获取blob数据
//         params: { filename: 'LS.xlsx' },
//       });

//       // 使用 FileReader 来读取 Blob
//       const fileReader = new FileReader();
//       fileReader.onload = (e) => {
//         const buffer = e.target?.result as ArrayBuffer;
//         if (buffer) {
//           const workbook = XLSX.read(buffer, { type: 'buffer', cellStyles: true });

//           const wsname = workbook.SheetNames[0];
//           const ws = workbook.Sheets[wsname];
//           console.log(ws);
//           const range = XLSX.utils.decode_range(ws['!ref']);

//           const jsonOutput: any[][] = XLSX.utils.sheet_to_json(ws, { header: 1, raw: false, defval: null });

//           const styles: { [cellRef: string]: React.CSSProperties } = {};

//           // 提取样式
//           for (let R = range.s.r; R <= range.e.r; ++R) {
//             for (let C = range.s.c; C <= range.e.c; ++C) {
//               const cellRef = XLSX.utils.encode_cell({ r: R, c: C });
//               const cell = ws[cellRef];
//               if (cell && cell.s) {
//                 styles[cellRef] = {
//                   backgroundColor: cell.s.fill && cell.s.fill.fgColor ? `#${cell.s.fill.fgColor.rgb.slice(2)}` : undefined,
//                   color: cell.s.font && cell.s.font.color ? `#${cell.s.font.color.rgb.slice(2)}` : undefined,
//                   textAlign: cell.s.alignment?.horizontal,
//                   verticalAlign: cell.s.alignment?.vertical,
//                 };
//               }
//             }
//           }

//           if (jsonOutput.length > 0) {
//             console.log(jsonOutput);
//             const headers: string[] = jsonOutput[0].map((cell: any) => String(cell));
//             const data: (string | null)[][] = jsonOutput.slice(1).map((row: any[]) =>
//               row.map((cell: any) => (cell !== undefined ? String(cell) : null))
//             );

//             setExcelData({
//               headers,
//               data,
//               merges: ws['!merges'] || [],
//               styles,
//             });
//           }
//         }
//       };

//       // 读取 Blob 数据
//       fileReader.readAsArrayBuffer(response.data);
//     } catch (error) {
//       console.error('Error fetching the Excel file:', error);
//     }
//   };

//   const applyMerges = (rowIndex: number, colIndex: number) => {
//     for (const merge of excelData.merges) {
//       if (merge.s.r <= rowIndex && merge.e.r >= rowIndex && merge.s.c <= colIndex && merge.e.c >= colIndex) {
//         if (merge.s.r === rowIndex && merge.s.c === colIndex) {
//           return {
//             rowSpan: merge.e.r - merge.s.r + 1,
//             colSpan: merge.e.c - merge.s.c + 1,
//           };
//         }
//         return { display: 'none', overflow: 'hidden' };
//       }
//     }
//     return {};
//   };

//   const getStyle = (rowIndex: number, colIndex: number) => {
//     const cellRef = XLSX.utils.encode_cell({ r: rowIndex, c: colIndex });
//     return excelData.styles[cellRef] || {};
//   };

//   return (
//     <div>
//       {/* Excel 文件内容将在这里被渲染 */}
//       <table>
//         <thead>
//           {/* <tr>
//             {excelData.headers.map((header, index) => (
//               <th key={index}>{header}</th>
//             ))}
//           </tr> */}
//         </thead>
//         <tbody>
//           {excelData.data.map((row, rowIndex) => (
//             <tr key={rowIndex}>
//               {row.map((cell, colIndex) => {
//                 const cellRef = XLSX.utils.encode_cell({ r: rowIndex + 1, c: colIndex });
//                 const style = excelData.styles[cellRef] || {};
//                 return (
//                   <td key={colIndex} style={style}>
//                     {cell}
//                   </td>
//                 );
//               })}
//             </tr>
//           ))}
//         </tbody>
//       </table>
//     </div>
//   );
// };

// export default ExcelReader;

import React, { useState, useEffect } from 'react';
import axios from 'axios';
import * as XLSX from 'xlsx';
import config from './utils';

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

interface ExcelCellStyle {
  border?: string;
  textAlign?: 'center';
  fontFamily?: string;
  fontSize?: number;
  fontWeight?: 'bold';
  fontStyle?: 'italic';
}

interface ExcelData {
  headers: string[];
  data: (string | null)[][];
  merges: XLSX.Range[];
  styles: { [cellRef: string]: React.CSSProperties };
}

const ExcelReader = ({filename}: {filename: string}) => {
  const [excelData, setExcelData] = useState<ExcelData>({
    headers: [],
    data: [],
    merges: [],
    styles: {},
  });
  const [worksheet, setWorksheet] = useState<XLSX.WorkSheet | null>(null);

  const { baseURL } = config;

  useEffect(() => {
    fetchExcelFile();
  }, []);

  const fetchExcelFile = async () => {
    try {
      const response = await axios.get(`${baseURL}/getSrcFile`, {
        responseType: 'blob',
        params: { filename: filename }, // 替换为实际文件名
      });

      const fileReader = new FileReader();
      fileReader.onload = (e) => {
        const arrayBuffer = e.target?.result as ArrayBuffer;
        if (arrayBuffer) {
          const workbook = XLSX.read(arrayBuffer, { type: 'buffer', cellStyles: true });
          const firstSheetName = workbook.SheetNames[0];
          const ws = workbook.Sheets[firstSheetName];
          setWorksheet(ws); // 更新状态以存储工作表对象
          console.log(ws);

          const range = XLSX.utils.decode_range(ws['!ref']);
          const merges = ws['!merges'] as XLSX.Range[];
          const headers = XLSX.utils.sheet_to_json(ws, { header: 1 })[0] as string[];
          const data = XLSX.utils.sheet_to_json(ws, { header: 1, raw: false }).slice(1) as (string | null)[][];
          console.log(headers, data);

          const styles: { [cellRef: string]: React.CSSProperties } = {};
          for (let R = range.s.r; R <= range.e.r; ++R) {
            for (let C = range.s.c; C <= range.e.c; ++C) {
              const cellRef = XLSX.utils.encode_cell({ r: R, c: C });
              const cell = ws[cellRef];
              if (cell) {
                styles[cellRef] = getCellStyle(cell);
              }
            }
          }

          setExcelData({
            headers,
            data,
            merges,
            styles,
          });
        }
      };
      fileReader.readAsArrayBuffer(response.data);
    } catch (error) {
      console.error('Error fetching the Excel file:', error);
    }
  };

  const getCellStyle = (cell: XLSX.CellObject): React.CSSProperties => {
    if (cell && cell.s) {
      return {
        backgroundColor: cell.s.fill?.fgColor?.rgb ? `#${cell.s.fill.fgColor.rgb.slice(2)}` : undefined,
        color: cell.s.font?.color?.rgb ? `#${cell.s.font.color.rgb.slice(2)}` : undefined,
        textAlign: cell.s.alignment?.horizontal,
        verticalAlign: cell.s.alignment?.vertical,
        borderBottom: cell.s.border?.bottom?.style ? '1px solid' : '',
        borderRight: cell.s.border?.right?.style ? '1px solid' : '',
      };
    }
    return {};
  };

  const applyMerges = (rowIndex: number, colIndex: number) => {
    const merge = excelData.merges.find((merge) => {
      return (
        merge.s.r <= rowIndex && merge.e.r >= rowIndex &&
        merge.s.c <= colIndex && merge.e.c >= colIndex
      );
    });

    if (merge) {
      if (merge.s.r === rowIndex && merge.s.c === colIndex) {
        return {
          rowSpan: merge.e.r - merge.s.r + 1,
          colSpan: merge.e.c - merge.s.c + 1,
        };
      }
      return { display: 'none' };
    }
    return {};
  };

  if (!worksheet) return <div>Loading...</div>;

  return (
    <div>
      <table>
        <thead>
          <tr>
            {excelData.headers.map((header, index) => (
              <th key={index}>{header}</th>
            ))}
          </tr>
        </thead>
        <tbody>
          {excelData.data.map((row, rowIndex) => (
            <tr key={rowIndex}>
              {row.map((cell, colIndex) => {
                const cellRef = XLSX.utils.encode_cell({ r: rowIndex + 1, c: colIndex });
                console.log(cellRef);
                const style = { ...applyMerges(rowIndex, colIndex), ...getCellStyle(worksheet[cellRef]) };
                return (
                  <td key={cellRef} style={style} colSpan={style.colSpan} rowSpan={style.rowSpan}>
                    {cell}
                    {/* {rowIndex}
                    {cellRef } */}
                  </td>
                );
              })}
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );

  // return (
  //   <Card>
  //     <CardHeader>
  //       <CardTitle>Excel Data</CardTitle>
  //     </CardHeader>

  //     <CardContent>
  //       <Table>
  //         <TableHead>
  //           <TableRow>
  //             {excelData.headers.map((header, index) => (
  //               <TableHeader key={index}>{header}</TableHeader>
  //             ))}
  //           </TableRow>
  //         </TableHead>

  //         <TableBody>
  //           {excelData.data.map((row, rowIndex) => (
  //             <TableRow key={rowIndex}>
  //               {row.map((cell, colIndex) => {
  //                 const cellRef = XLSX.utils.encode_cell({ r: rowIndex + 1, c: colIndex });
  //                 const style = { ...applyMerges(rowIndex, colIndex), ...getCellStyle(worksheet[cellRef]) };
  //                 return (
  //                   <TableCell key={cellRef} style={style}>
  //                     {cell}
  //                   </TableCell>
  //                 );
  //               })}
  //             </TableRow>
  //           ))}
  //         </TableBody>
  //       </Table>
  //     </CardContent>
  //   </Card>
  // );

};


export default ExcelReader;