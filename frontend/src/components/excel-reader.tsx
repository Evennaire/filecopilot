import React, { useState, useEffect, useRef } from 'react';
import axios from 'axios';
import config from './utils';
import { Tabs } from 'antd';
import { set } from 'date-fns';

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

import {
  Popover,
  PopoverContent,
  PopoverTrigger,
} from "@/components/ui/popover"

import AuditInfo from "@/components/audit-info2"
import '@/css/style.css'

interface ExcelData {
  sheetName: string;
  rows: { values: any, style: React.CSSProperties, colSpan?: number, rowSpan?: number }[][];
  merges: Array<{ startRow: number, startCol: number, endRow: number, endCol: number }>;
}

interface QuickTableInfo {
  table_title: string;
  table_extra_info: [string, string | null, number, number, number, number][];
  subtables?: QuickSubtable[];
  // table_content?: number[];
  // header_row?: number[];
}

interface QuickSubtable {
  table_title: string;
  table_extra_info: any[];
  table_content: number[];
  header_row: number[];
  entity_col: number;
}

interface QuickData {
  [key: string]: QuickTableInfo;
}

const { TabPane } = Tabs;

const ExcelReader = ({ filename }: { filename: string }) => {
  const [excelData, setExcelData] = useState<ExcelData[]>([]);
  const [quickData, setQuickData] = useState<QuickData>({});
  const { baseURL } = config;

  useEffect(() => {
    getAllData();
  }, [filename]);

  const getAllData = async () => {
    axios.get(`${baseURL}/getTableQuick`, {
      params: {
        filename: filename
      }
    })
    .catch(error => {
      if (axios.isAxiosError(error) && error.response && error.response.status === 404) {
        // 返回一个新的Promise，以便可以使用.then()处理它
        return axios.get(`${baseURL}/getTableQuick`, {
          params: { filename: "LS" } // 使用默认 filename: "LS"
        });
      }
      // 如果不是404错误，或者你不希望在其他类型的错误后继续，则抛出错误让后续的.catch()处理
      return Promise.reject(error);
    })
    .then((response) => {
      const quickRes = response.data['payload'] as QuickData;
      // console.log(res);
      setQuickData(quickRes);

      Object.entries(quickRes).forEach(([sheetName, sheetData]) => {
        if (sheetData.subtables) {
          updateTableAreas(sheetData.subtables, sheetName);
        }
      });
    })

    try {
      const response = await axios.get(`${baseURL}/getSrcFile`, {
        responseType: 'blob',
        params: { filename: filename },
      });

      const fileReader = new FileReader();
      fileReader.onload = async (e) => {
        const buffer = e.target?.result as ArrayBuffer;
        if (!buffer) return;

        const workbook = new ExcelJS.Workbook();
        await workbook.xlsx.load(buffer);
        const loadedData: ExcelData[] = [];

        workbook.eachSheet((worksheet) => {
          if (!worksheet.state || worksheet.state === 'visible') {
            // console.log(worksheet);
            const sheetRows: ExcelData['rows'] = [];
            worksheet.eachRow({ includeEmpty: true }, (row, rowNumber: number) => {
              const rowData: { values: any, style: React.CSSProperties | null }[] = Array(row.cellCount).fill(null);
              row.eachCell({ includeEmpty: true }, (cell, colNumber: number) => {
                let cellStyle: React.CSSProperties = {};
              
                // 处理填充色
                if (cell.style?.fill?.type === 'pattern' && cell.style.fill.pattern === 'solid' && cell.style.fill.fgColor?.argb) {
                  cellStyle.backgroundColor = `#${cell.style.fill.fgColor.argb.substring(2)}`;
                }
              
                // 处理字体
                if (cell.style?.font) {
                  if (cell.style.font.bold) {
                    cellStyle.fontWeight = 'bold';
                  }
                  if (cell.style.font.size) {
                    const displayFontSize = cell.style.font.size + 2; // 【适度放大字号】
                    cellStyle.fontSize = `${displayFontSize}px`;
                  }
                  if (cell.style.font.color?.argb) {
                    cellStyle.color = `#${cell.style.font.color.argb.substring(2)}`;
                  }
                }
              
                // 处理水平对齐
                if (cell.style?.alignment?.horizontal) {
                  cellStyle.textAlign = cell.style.alignment.horizontal as 'left' | 'center' | 'right';
                }
              
                // 处理边框
                // console.log(cell.style);
                if (cell.style?.border) {
                  const borders = ['top', 'bottom', 'left', 'right'];
                  const cssPropertyNames = ['borderTop', 'borderBottom', 'borderLeft', 'borderRight'];
                  borders.forEach(border => {
                    if (cell.style.border[border]) {
                      // const borderColor = `#${cell.style.border[border].color?.argb?.substring(2)}`;
                      let borderColor = '#000000'; // 默认黑色
                      if (cell.style.border[border].color?.argb) {
                        borderColor = `#${cell.style.border[border].color.argb.substring(2)}`; // 从ARGB转换为HEX
                      } 
                      // else if (cell.style.border[border].color?.indexed) {
                      //   borderColor = getColorFromIndex(cell.style.border[border].color.indexed); // 将indexed转换为HEX（假设存在此函数）
                      // }
                      const borderStyle = 'solid'; // 默认边框是实线
                      // console.log(border, borderColor);
                      cellStyle[cssPropertyNames[borders.indexOf(border)] as 'borderTop' | 'borderBottom' | 'borderLeft' | 'borderRight'] = `1px ${borderStyle} ${borderColor}`;
                    }
                  });
                }

                cellStyle.whiteSpace = 'pre-wrap'; // 保留空格和换行
                
                let cellValue = cell.value;
                if (cell.value instanceof Date) cellValue = cell.value.toLocaleDateString();
                if (typeof cell.value === 'number') cellValue = new Intl.NumberFormat().format(cell.value);

                rowData[colNumber - 1] = { values: cellValue, style: cellStyle };
              });
              sheetRows[rowNumber - 1] = rowData;
            });

            const mes = worksheet.model.merges as string[];
            const parsedMerges = parseMerges(mes);
            applyMerges(sheetRows, parsedMerges);
            loadedData.push({ sheetName: worksheet.name, rows: sheetRows, merges: parsedMerges });
          }
        });

        setExcelData(loadedData);
      };

      fileReader.readAsArrayBuffer(response.data);
      
    } catch (error) {
      console.error('Error fetching the Excel file:', error);
    }
  };

  const parseMerges = (mergeCells: string[]) => {
    return mergeCells.map(merge => {
      const [start, end] = merge.split(':');
      const startIndices = cellToIndices(start);
      const endIndices = cellToIndices(end);
      return {
        startRow: startIndices[0] - 1,
        startCol: startIndices[1] - 1,
        endRow: endIndices[0] - 1,
        endCol: endIndices[1] - 1
      };
    });
  };

  const cellToIndices = (cell: string) => {
    const columnPart = cell.match(/[A-Z]+/)[0];
    const rowPart = +cell.match(/\d+/)[0];
    const col = columnPart.split('').reduce((sum, ch) => sum * 26 + (ch.charCodeAt(0) - 'A'.charCodeAt(0) + 1), 0);
    return [rowPart, col];
  };

  const applyMerges = (rows: ExcelData['rows'], merges: ExcelData['merges']) => {
    merges.forEach(({ startRow, startCol, endRow, endCol }) => {
      for (let r = startRow; r <= endRow; r++) {
        for (let c = startCol; c <= endCol; c++) {
          if (r !== startRow || c !== startCol) {
            rows[r][c] = null; // 标记非主单元格为null（被合并的单元格部分）
          }
        }
      }
      const span = {
        colSpan: endCol - startCol + 1,
        rowSpan: endRow - startRow + 1,
      };
      Object.assign(rows[startRow][startCol], span);
    });
  };
 
  interface TableArea {
    startRow: number;
    endRow: number;
    startCol: number;
    endCol: number;
    lineStyle?: string;
    backgroundColor?: string;
    priority: number; // 展示优先级
  }
  const [tableAreas, setTableAreas] = useState<{ [sheetName: string]: TableArea[] }>({});

  const updateTableAreas = (subtables: QuickSubtable[], sheetName: string) => {
    const newTableAreas: TableArea[] = [];
    const colors = ['green', 'fuchsia', 'blue', 'orange', 'navy', 'purple']; // 按需调整颜色
  
    subtables.forEach((subtable, idx) => {
      const [startRow, endRow, startCol, endCol] = subtable.table_content.map(v => v - 1);
      const color = colors[idx % colors.length];
      const lineStyle = `2px double ${color}`;
  
      newTableAreas.push({ startRow, endRow, startCol, endCol, lineStyle, priority: 3});
  
      // 处理header行和entity列的样式
      subtable.header_row.forEach(hr => {
        const headerRow = hr - 1;
        newTableAreas.push({
          startRow: headerRow,
          endRow: headerRow,
          startCol,
          endCol,
          lineStyle: `2px dashed ${color}`,
          priority: 2
        });
      });
  
      const entityCol = subtable.entity_col - 1;
      newTableAreas.push({
        startRow,
        endRow,
        startCol: entityCol,
        endCol: entityCol,
        lineStyle: `2px dashed ${color}`,
        priority: 2
      });
    });

    // 确保区域按优先级排序，priority大的后更新
    newTableAreas.sort((a, b) => a.priority - b.priority);
  
    setTableAreas(prevAreas => ({ ...prevAreas, [sheetName]: newTableAreas }));
  };

  const calculateAreaStyle = (rowIndex: number, colIndex: number, areas: TableArea[]): React.CSSProperties => {
    let cellStyle: React.CSSProperties = {};
    const addSingleAreaStyle = (area: TableArea) => {
      if (rowIndex >= area.startRow && rowIndex <= area.endRow && colIndex >= area.startCol && colIndex <= area.endCol) {
        if (area.lineStyle) {
          if (rowIndex === area.startRow) cellStyle.borderTop = area.lineStyle;
          if (rowIndex === area.endRow) cellStyle.borderBottom = area.lineStyle;
          if (colIndex === area.startCol) cellStyle.borderLeft = area.lineStyle;
          if (colIndex === area.endCol) cellStyle.borderRight = area.lineStyle;
        }
        if (area.backgroundColor) {
          cellStyle.backgroundColor = area.backgroundColor;
        }
      }
    }
    areas.forEach(addSingleAreaStyle);
  
    if (selection) addSingleAreaStyle(selection);
    
    return cellStyle;
  };

  // 将数字索引（从0开始）转换为对应的Excel列字母编号（如0为A, 1为B,...，超过26再从AA开始）
  const indexToChar = (index: number) => {
    let s = '';
    while(index >= 0) {
      s = String.fromCharCode((index % 26) + 65) + s;
      index = Math.floor(index / 26) - 1;
    }
    return s;
  };

  // 数据单元格：在子表格范围内，且不在header_row或entity_col中
  const isDataCell = (rowIndex: number, colIndex: number, subtables: QuickSubtable[]): boolean => {
    // 遍历所有子表。
    for (const subtable of subtables) {
      const [startRow, endRow, startCol, endCol] = subtable.table_content.map(v => v - 1);
      // 判断当前单元格是否在当前子表的范围内。
      if (rowIndex >= startRow && rowIndex <= endRow && colIndex >= startCol && colIndex <= endCol) {
        const isHeaderRow = subtable.header_row.map(v => v - 1).includes(rowIndex);
        const isEntityCol = subtable.entity_col - 1 === colIndex;
        // 如果该单元格不是任何特殊列或行，且在子表范围内，它是一个数据单元格。
        if (!isHeaderRow && !isEntityCol) {
          return true;
        }
      }
    }
    return false;
  };

  // 支持区域选择
  // interface SelectionArea {
  //   startRow: number;
  //   startCol: number;
  //   endRow: number;
  //   endCol: number;
  // }
  
  // const [selection, setSelection] = useState<SelectionArea | null>(null);
  const [selection, setSelection] = useState<TableArea | null>(null);
  const selectionPriority: number = 10;
  const [isSelecting, setIsSelecting] = useState<boolean>(false);
  const [initialClick, setInitialClick] = useState<{ row: number, col: number } | null>(null);
  const [dragging, setDragging] = useState<boolean>(false);
  const [activeHandle, setActiveHandle] = useState<string | null>(null);

  const updateSelectionArea = (startRow: number, startCol: number, endRow: number, endCol: number) => {
    setSelection({ startRow, startCol, endRow, endCol, priority: selectionPriority, backgroundColor: 'lightblue'});
    // setSelection({ startRow, startCol, endRow, endCol, priority: selectionPriority, backgroundColor: 'lightblue', lineStyle: '1px solid blue'});
  };
  
  const handleMouseDown = (rowIndex: number, colIndex: number, event: React.MouseEvent) => {
    setIsSelecting(true);
    setInitialClick({ row: rowIndex, col: colIndex });
    updateSelectionArea(rowIndex, colIndex, rowIndex, colIndex);
  };

  const handleMouseOver = (rowIndex: number, colIndex: number) => {
    if (isSelecting && initialClick) {
      const startRow = Math.min(initialClick.row, rowIndex);
      const endRow = Math.max(initialClick.row, rowIndex);
      const startCol = Math.min(initialClick.col, colIndex);
      const endCol = Math.max(initialClick.col, colIndex);
      updateSelectionArea(startRow, startCol, endRow, endCol);
    }
    if (dragging && selection && activeHandle) {
      let { startRow, startCol, endRow, endCol } = selection;
  
      switch (activeHandle) {
        case 'top-left':
          if (rowIndex <= endRow && colIndex <= endCol) {
            startRow = rowIndex;
            startCol = colIndex;
          }
          break;
        case 'top-right':
          if (rowIndex <= endRow && colIndex >= startCol) {
            startRow = rowIndex;
            endCol = colIndex;
          }
          break;
        case 'bottom-left':
          if (rowIndex >= startRow && colIndex <= endCol) {
            endRow = rowIndex;
            startCol = colIndex;
          }
          break;
        case 'bottom-right':
          if (rowIndex >= startRow && colIndex >= startCol) {
            endRow = rowIndex;
            endCol = colIndex;
          }
          break;
      }
      updateSelectionArea(
        Math.min(startRow, endRow),
        Math.min(startCol, endCol),
        Math.max(startRow, endRow),
        Math.max(startCol, endCol),
      );
    }
  };

  const handleMouseUp = () => {
    setIsSelecting(false);
    setInitialClick(null);
    setDragging(false);
    setActiveHandle(null); // 清除激活的手柄
  };

  const getResizeHandles = (rowIndex: number, colIndex: number, selection: TableArea | null): { style: React.CSSProperties, handleId: string }[] => {
    if (!selection) return [];
    const { startRow, startCol, endRow, endCol } = selection;
    const handles: { style: React.CSSProperties, handleId: string }[] = [];
  
    // 添加手柄和对应的标识符
    if (rowIndex === startRow && colIndex === startCol) {
      handles.push({
        style: { top: '0', left: '0', cursor: 'nwse-resize', position: 'absolute', width: '10px', height: '10px' },
        handleId: 'top-left'
      });
    }
    if (rowIndex === startRow && colIndex === endCol) {
      handles.push({
        style: { top: '0', right: '0', cursor: 'nesw-resize', position: 'absolute', width: '10px', height: '10px' },
        handleId: 'top-right'
      });
    }
    if (rowIndex === endRow && colIndex === startCol) {
      handles.push({
        style: { bottom: '0', left: '0', cursor: 'nesw-resize', position: 'absolute', width: '10px', height: '10px' },
        handleId: 'bottom-left'
      });
    }
    if (rowIndex === endRow && colIndex === endCol) {
      handles.push({
        style: { bottom: '0', right: '0', cursor: 'nwse-resize', position: 'absolute', width: '10px', height: '10px' },
        handleId: 'bottom-right'
      });
    }
    return handles;
  };
  
  const handleDragHandleMouseDown = (event: React.MouseEvent, handleId: string) => {
    event.stopPropagation(); // 阻止事件冒泡到单元格的MouseDown事件
    setDragging(true);
    setActiveHandle(handleId); // 设置当前激活的手柄
  };

  // return (
  //   <div className="justify-between items-center">
  //     <Card className="justify-between items-center" style={{ border: '0px', padding: '15px' }}>
  //       <Tabs defaultActiveKey="0">
  //         {excelData.map((sheet, index) => (
  //           <TabPane tab={sheet.sheetName} key={index}>
  //             <div style={{ marginBottom: '20px' }}>
  //               <Table>
  //                 <TableHeader>
  //                   <TableRow>
  //                   <TableCell className="text-muted-foreground">◢</TableCell> {/* 左上角留空 */}
  //                     {sheet.rows[0]?.map((_, colIndex) => (
  //                       <TableCell key={colIndex} className="text-muted-foreground" style={{ textAlign: 'center' }}>
  //                         {indexToChar(colIndex)}
  //                       </TableCell>
  //                     ))}
  //                   </TableRow>
  //                 </TableHeader>

  //                 <TableBody>
  //                   {sheet.rows.map((row, rowIndex) => (
  //                     <TableRow key={rowIndex}>
  //                       <TableCell className="text-muted-foreground">{rowIndex + 1}</TableCell> {/* 行编号 */}
  //                       {row.map((cell, colIndex) => {
  //                         let cellBorderStyle = {};
  //                         let includePopover = true;
                          
  //                         if (quickData[sheet.sheetName]?.subtables) {
  //                           cellBorderStyle = calculateBorderStyle(rowIndex, colIndex, quickData[sheet.sheetName].subtables);
  //                           includePopover = isDataCell(rowIndex, colIndex, quickData[sheet.sheetName].subtables);
  //                         }

  //                         const cellStyle = cell ? { ...cell.style, ...cellBorderStyle } : cellBorderStyle;

  //                         {/* 不用TableCell，防止样式覆盖 */}
  //                         return (
  //                           cell && <td key={colIndex} style={cellStyle} colSpan={cell.colSpan} rowSpan={cell.rowSpan}>
  //                             {includePopover ?
  //                               <Popover>
  //                                 <PopoverTrigger>{cell.values}</PopoverTrigger>
  //                                 <PopoverContent style={{width:'380px', height:'400px'}}>
  //                                   <AuditInfo src={{
  //                                       src_file_name: filename,
  //                                       src_page: sheet.sheetName,
  //                                       src_row: rowIndex + 1,
  //                                       src_col: colIndex + 1,
  //                                   }}/>
  //                                 </PopoverContent>
  //                               </Popover>
  //                               : cell.values
  //                             }
  //                           </td>
  //                         );
  //                       })}
  //                     </TableRow>
  //                   ))}
  //                 </TableBody>
  //               </Table>
  //             </div>
  //           </TabPane>
  //         ))}
  //       </Tabs>
  //     </Card>
  //   </div>
  // );

  return (
    <div className="justify-between items-center" onMouseUp={handleMouseUp}>
      <Card className="justify-between items-center" style={{ border: '0px', padding: '15px' }}>
        <Tabs defaultActiveKey="0" onChange={() => setSelection(null)}>
          {excelData.map((sheet, index) => (
            <TabPane tab={sheet.sheetName} key={index}>
              <div style={{ marginBottom: '20px' }}>
                <Table>
                  <TableHeader>
                    <TableRow>
                      {/* 左上角留空 */}
                      <TableCell className="text-muted-foreground" style={{ textAlign: 'center', width: '30px' }}>◢</TableCell> 
                      {sheet.rows[0]?.map((_, colIndex) => (
                        <TableCell key={colIndex} className="text-muted-foreground" style={{ textAlign: 'center' }}>
                          {indexToChar(colIndex)}
                        </TableCell>
                      ))}
                    </TableRow>
                  </TableHeader>
  
                  <TableBody>
                    {sheet.rows.map((row, rowIndex) => (
                      <TableRow key={rowIndex}>
                        {/* 行编号 */}
                        <TableCell className="text-muted-foreground" style={{ textAlign: 'center' }}>{rowIndex + 1}</TableCell> 
                        {row.map((cell, colIndex) => {
                          // let cellBorderStyle = {};
                          let includePopover = true;
                          
                          if (quickData[sheet.sheetName]?.subtables) {
                            // cellBorderStyle = calculateBorderStyle(rowIndex, colIndex, quickData[sheet.sheetName].subtables);
                            includePopover = isDataCell(rowIndex, colIndex, quickData[sheet.sheetName].subtables);
                          }
                          
                          // const isSelected = false;  // 可以禁用选择功能
                          // const isSelected = checkIsSelected(rowIndex, colIndex);
                          const cellStyle = {
                            ...cell?.style,
                            ...calculateAreaStyle(rowIndex, colIndex, tableAreas[sheet.sheetName] || []),
                            // backgroundColor: isSelected ? 'lightblue' : cell?.style.backgroundColor,
                            position: 'relative' as 'relative', // 为了定位拖动手柄
                          };
  
                          return (
                            cell && <td
                              // className={`${dragging ? 'no-select' : ''}`}
                              className='no-select' // 禁止选中文本
                              key={colIndex}
                              style={cellStyle}
                              colSpan={cell.colSpan}
                              rowSpan={cell.rowSpan}
                              onMouseDown={(e) => handleMouseDown(rowIndex, colIndex, e)}
                              onMouseOver={() => handleMouseOver(rowIndex, colIndex)}
                              onMouseUp={handleMouseUp}
                            >
                              {includePopover ?
                                <Popover>
                                  <PopoverTrigger>{cell.values}</PopoverTrigger>
                                  <PopoverContent style={{width:'380px', height:'400px'}}>
                                    <AuditInfo src={{
                                        src_file_name: filename,
                                        src_page: sheet.sheetName,
                                        src_row: rowIndex + 1,
                                        src_col: colIndex + 1,
                                    }}/>
                                  </PopoverContent>
                                </Popover>
                                : cell.values
                              }
                            { getResizeHandles(rowIndex, colIndex, selection).map((handle, index) => (
                              <div
                                key={index}
                                className="drag-handle"
                                onMouseDown={(e) => handleDragHandleMouseDown(e, handle.handleId)}
                                style={handle.style}
                              />
                            ))}
                            </td>
                          );
                        })}
                      </TableRow>
                    ))}
                  </TableBody>
                </Table>
              </div>
            </TabPane>
          ))}
        </Tabs>
      </Card>
    </div>
  );

};

export default ExcelReader;