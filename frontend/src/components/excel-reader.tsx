import React, { useState, useEffect, useRef } from 'react';
import axios from 'axios';
import config, { SrcInfo } from './utils';
// import { Tabs } from 'antd';
// const { TabPane } = Tabs;
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs"

import { 
  Accordion, 
  AccordionItem, 
  AccordionTrigger, 
  AccordionContent 
} from '@/components/ui/accordion';

import { Button } from '@/components/ui/button';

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

import { ScrollArea, ScrollBar } from "@/components/ui/scroll-area"
import { Badge } from "@/components/ui/badge"
import { Label } from '@/components/ui/label';

import AuditInfo from "@/components/audit-info2"
import '@/css/style.css'
import { Pencil1Icon } from '@radix-ui/react-icons';
import { sub } from 'date-fns';

interface ExcelData {
  sheetName: string;
  rows: { value: any, style: React.CSSProperties, colSpan?: number, rowSpan?: number }[][];
  merges: Array<{ startRow: number, startCol: number, endRow: number, endCol: number }>;
}

interface QuickTableInfo {
  table_title: string;
  table_extra_info: [string, string | null, number, number, number, number][];
  subtables?: QuickSubtable[];
  // data_area?: number[];
  // header_rows?: number[];
}

interface QuickSubtable {
  table_title: string;
  table_extra_info: any[];
  data_area: number[];
  header_rows: number[];
  entity_col: number;
}

interface QuickData {
  [key: string]: QuickTableInfo;
}

interface ExcelReaderProps {
  initialFilename: string;
  // initialSheetName?: string;
  // initialRow?: number;
  // initialCol?: number;
  initialSrcInfo?: SrcInfo;
  pageHeight: number;
  pageWidth: number;
  previewMode?: boolean;
}

// const ExcelReader = ({ initialFilename, pageHeight, pageWidth }: { initialFilename: string, pageHeight: number, pageWidth: number }) => {
const ExcelReader = ({ initialFilename, initialSrcInfo, pageHeight, pageWidth, previewMode=false }: ExcelReaderProps) => {
  const [excelData, setExcelData] = useState<ExcelData[]>([]);
  const [quickData, setQuickData] = useState<QuickData>({});
  const [filename, setFilename] = useState<string>(initialFilename);  // 使用外部传入的初始文件名
  const { baseURL, database_name } = config;

  useEffect(() => {
    getAllData();
  }, [filename]);

  useEffect(() => { // 支持初始定位到指定单元格
    const { src_file_name, src_page, src_row, src_col } = initialSrcInfo || {};
    if (src_page && excelData.length > 0) {
      const sheetIndex = excelData.findIndex(sheet => sheet.sheetName === src_page);
      if (sheetIndex !== -1) {
        setActiveSheetIndex(sheetIndex);
        if (src_row && src_col) {
          const row = src_row - 1; // 转换为0-based index
          const col = src_col - 1; // 转换为0-based index
          updateSelectionArea(row, col, row, col, '2px dashed red', 'rgba(255, 240, 50, 0.6)'); // 高亮为黄色半透明
          scrollToCell(row, col);
        }
      }
    }
  }, [excelData]);

  const getAllData = async () => {
    axios.get(`${baseURL}/getTableQuick`, {
      params: {
        filename: filename,
        database_name: database_name
      }
    })
    .catch(error => {
      if (axios.isAxiosError(error) && error.response && error.response.status === 404) {
        // 返回一个新的Promise，以便可以使用.then()处理它
        return axios.get(`${baseURL}/getTableQuick`, {
          params: { filename: "LS", database_name: database_name } // 使用默认 filename: "LS"
        });
      }
      // 如果不是404错误，或者你不希望在其他类型的错误后继续，则抛出错误让后续的.catch()处理
      return Promise.reject(error);
    })
    .then((response) => {
      const quickRes = response.data['payload'] as QuickData; // table_extra_info 多了一项，但暂不影响
      // console.log(quickRes);
      setQuickData(quickRes);

      updateTableAreas(quickRes);
    })

    try {
      const response = await axios.get(`${baseURL}/getSrcFile`, {
        responseType: 'blob',
        params: { filename: filename, database_name: database_name },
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
            console.log(worksheet);
            const sheetRows: ExcelData['rows'] = [];
            let lastNonEmptyRow = 0;
            worksheet.eachRow({ includeEmpty: true }, function(row, rowNumber) {
              if (row.values.length > 1) lastNonEmptyRow = rowNumber;
            });
            worksheet.eachRow({ includeEmpty: true }, (row, rowNumber: number) => {
              if (rowNumber > lastNonEmptyRow) return; // 跳过末尾空行
              const rowData: { value: any, style: React.CSSProperties | null }[] = Array(row.cellCount).fill(null);
              row.eachCell({ includeEmpty: true }, (cell, colNumber: number) => {
                let cellStyle: React.CSSProperties = {};
                let contentStyle: React.CSSProperties = {};

                // 处理行高、列宽
                cellStyle.height = `${row.height * 1.8 || 28}px`;  // 若无，则设置默认值
                // cellStyle.minHeight = `${row.height * 2 || 30}px`;
                const columnWidth = worksheet.getColumn(colNumber).width || 10;  // 默认宽度为10，如果没有指定
                cellStyle.width = `${columnWidth}ch`;  // 使用`ch`单位来模拟字符宽度
                cellStyle.minWidth = `${columnWidth * 0.6}ch`;
                cellStyle.maxWidth = `${columnWidth * 2}ch`;
              
                // 处理填充色
                if (cell.style?.fill?.type === 'pattern' && cell.style.fill.pattern === 'solid' && cell.style.fill.fgColor?.argb) {
                  cellStyle.background = `#${cell.style.fill.fgColor.argb.substring(2)}`;
                }
              
                // 处理字体
                if (cell.style?.font) {
                  if (cell.style.font.bold) cellStyle.fontWeight = 'bold';
                  // TODO 这两项只有在popover内层才生效
                  if (cell.style.font.italic) contentStyle.fontStyle = 'italic';
                  if (cell.style.font.underline) contentStyle.textDecoration = 'underline';

                  if (cell.style.font.size) {
                    const displayFontSize = cell.style.font.size + 2; // 【适度放大字号】
                    cellStyle.fontSize = `${displayFontSize}px`;
                  }
                  if (cell.style.font.color?.argb) {
                    cellStyle.color = `#${cell.style.font.color.argb.substring(2)}`;
                  }
                }
              
                // 处理水平、垂直对齐
                if (cell.style?.alignment?.horizontal) {
                  cellStyle.textAlign = cell.style.alignment.horizontal as 'left' | 'center' | 'right';
                }
                if (cell.style?.alignment?.vertical) {
                  cellStyle.verticalAlign = cell.style.alignment.vertical as 'top' | 'middle' | 'bottom';
                }
              
                // 处理边框
                // console.log(cell.style);
                if (cell.style?.border) {
                  // console.log(rowNumber, colNumber, cell.style.border)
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
                } else {
                  // 默认灰色border
                  cellStyle.border = '1px solid #E5E7EB'; // gray-200
                }

                // 是否自动换行
                cellStyle.whiteSpace = 'pre'; // 默认不换行
                // cellStyle.overflow = 'visable';  // 显示溢出内容
                if (cell.style?.alignment?.wrapText) {
                  cellStyle.whiteSpace = 'pre-wrap'; // 保留空格和换行
                }

                rowData[colNumber - 1] = { value: getCellDisplayContent(cell.value, contentStyle), style: cellStyle };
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

  const parseRichText = (richText: any) => {
    return richText.map((part: any) => {
      let style: React.CSSProperties = {};
      if (part.font) {
        if (part.font.bold) style.fontWeight = 'bold';
        if (part.font.italic) style.fontStyle = 'italic';
        if (part.font.underline) style.textDecoration = 'underline';
        if (part.font.color) style.color = part.font.color;
        if (part.font.name) style.fontFamily = part.font.name;
        if (part.font.sz) style.fontSize = `${part.font.sz}px`;
      }
      return <span style={style}>{part.text}</span>;
    })
  }

  function getCellDisplayContent(cellValue: any, contentStyle={}): any {
    // 如果contentStyle不是空对象，则在外层添加span
    if (Object.keys(contentStyle).length > 0)
      return <span style={contentStyle}>{getCellDisplayContent(cellValue)}</span>;
    if (typeof cellValue === 'number')
      return new Intl.NumberFormat('en-US',{maximumFractionDigits:2}).format(cellValue);
    // if (cellValue instanceof Date)
    //   return cellValue.toLocaleDateString();
    if (cellValue && typeof cellValue === 'object') {
      if (cellValue instanceof Date)
        return cellValue.toLocaleDateString();
      // 如果单元格是公式类型，使用公式的计算结果（递归处理）
      if (cellValue.result !== undefined)
        return getCellDisplayContent(cellValue.result);
      // 如果单元格是富文本类型，合并所有文本片段为一个字符串
      if (cellValue.richText)
        // return cellValue.richText.map(part => part.text).join('');
        return parseRichText(cellValue.richText);
      if (cellValue.text !== undefined)
        return getCellDisplayContent(cellValue.text);
      // 确保cellValue是一个可渲染的字符串或数字，避免出错
      return JSON.stringify(cellValue);
    }
    return cellValue;
  }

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
 
  // 以下实现表格区域相关逻辑
  interface TableArea {
    id: string; // 唯一标识符
    startRow: number;
    endRow: number;
    startCol: number;
    endCol: number;
    lineStyle?: string;
    background?: string;
    priority?: number; // 展示优先级
    label?: string;
    resizable: boolean; // 区域是否可以被调整大小
  }

  interface TableAreaUnit {
    areas: TableArea[];
    label?: string;
  }
  interface GroupedTableArea {
    groupTitle: string;
    // subAreas: TableArea[];
    areaUnits: TableAreaUnit[];
    priority?: number;
  }

  const [tableAreas, setTableAreas] = useState<{ [sheetName: string]: TableArea[] }>({});
  const [groupedTableAreas, setGroupedTableAreas] = useState<{ [sheetName: string]: GroupedTableArea[] }>({});

  type HandleId = 'top-left' | 'top-right' | 'bottom-left' | 'bottom-right';

  const updateTableAreas = (newQuickData: QuickData) => {
    const newTableAreas: { [sheetName: string]: TableArea[] } = {};
    const newGroupedTableAreas: { [sheetName: string]: GroupedTableArea[] } = {};
    Object.entries(newQuickData).forEach(([sheetName, sheetData]) => {
      const areas: TableArea[] = [];
      const groupedAreas: GroupedTableArea[] = [];
      const colors = ['green', 'fuchsia', 'blue', 'orange', 'navy', 'purple']; // 按需调整颜色

      const processTableExtraInfo = (
        tableExtraInfo: [string, string | null, number, number, number, number][],
        areas: TableArea[],
        // groupedAreas: GroupedTableArea[],
        areaUnits: TableAreaUnit[],
        // sheetName: string,
        baseId: string,
        colors: string[],
        // global: boolean // 是否为全局 table_extra_info
      ) => {
        tableExtraInfo.forEach((info, idx) => {
          const [key, value, keyRow, keyCol, valueRow, valueCol] = info;
          const color = colors[idx % colors.length];
          const areaUnit: TableAreaUnit = { areas: [], label: `Extra Info` };
          const addArea = (row: number, col: number, label: string, idSuffix: string, background: string) => {
            if (row !== -1 && col !== -1) {
              const extra_info_area: TableArea = {
                id: `${baseId}-extra-${idx}-${idSuffix}`,
                startRow: row - 1,
                endRow: row - 1,
                startCol: col - 1,
                endCol: col - 1,
                lineStyle: `2px dotted ${color}`,
                background,
                label,
                priority: 1,
                resizable: false
              }
              areas.push(extra_info_area);
              areaUnit.areas.push(extra_info_area);
            }
          };
          // Add key area if it's not overlapping with value
          if (!(keyRow === valueRow && keyCol === valueCol)) 
            addArea(keyRow, keyCol, `${key}`, 'key', 'khaki');

          addArea(valueRow, valueCol, `${value}`, 'value', 'beige');
          if (areaUnit.areas.length > 0) {
            if (areaUnit.areas.length === 1) // 如果只有一个区域，label同时展示key和value
              areaUnit.areas[0].label = `${key}: ${value}`;
            areaUnits.push(areaUnit);
          }
          
        });
      };

      const areaUnits: TableAreaUnit[] = [];
      // 处理sheet直接下属的table_extra_info
      processTableExtraInfo(sheetData.table_extra_info, areas, areaUnits, `${sheetName}`, colors);
      // 全局的groupedArea
      if (areaUnits.length > 0)
        groupedAreas.push({ groupTitle: sheetData.table_title, areaUnits, priority: 1 });

      sheetData.subtables?.forEach((subtable, subIdx) => {
        const subColor = colors[subIdx % colors.length];
        const baseId = `${sheetName}-sub-${subIdx}`;
        const [startRow, endRow, startCol, endCol] = subtable.data_area.map(v => v - 1);
        const areaUnits: TableAreaUnit[] = [];
        
        // 处理每个subtable的table_extra_info
        processTableExtraInfo(subtable.table_extra_info, areas, areaUnits, `${sheetName}-sub-${subIdx}`, colors);

        // 处理data_area
        const data_area: TableArea = {
          id: `${baseId}-content`,
          startRow,
          endRow,
          startCol,
          endCol,
          lineStyle: `2px double ${subColor}`,
          priority: 4,
          label: 'Data Area',
          resizable: true
        };
        areas.push(data_area);
        areaUnits.push({ areas: [data_area], label: '' });

        // 处理header_rows
        // TODO 能合并的区域合并
        subtable.header_rows.forEach(hr => {
          const headerRow = hr - 1;
          const header_row_area: TableArea = {
            id: `${baseId}-header-${hr}`,
            startRow: headerRow,
            endRow: headerRow,
            startCol,
            endCol,
            lineStyle: `2px dashed ${subColor}`,
            priority: 3,
            label: 'Header Row',
            resizable: true
          };
          areas.push(header_row_area);
          areaUnits.push({ areas: [header_row_area], label: '' });
        });

        // 处理entity_col
        if (subtable.entity_col) {
          const entityCol = subtable.entity_col - 1;
          const entity_col_area: TableArea = {
            id: `${baseId}-entity-${entityCol}`,
            startRow,
            endRow,
            startCol: entityCol,
            endCol: entityCol,
            lineStyle: `2px dashed ${subColor}`,
            priority: 2,
            label: 'Entity Column',
            resizable: true
          }
          areas.push(entity_col_area);
          areaUnits.push({ areas: [entity_col_area], label: '' });
        }
        groupedAreas.push({ groupTitle: subtable.table_title, areaUnits, priority: 2 });
      });
  
      // 确保区域按优先级排序，priority大的后更新
      areas.sort((a, b) => a.priority - b.priority);
      newTableAreas[sheetName] = areas;
      newGroupedTableAreas[sheetName] = groupedAreas;
    });
  
    setTableAreas(newTableAreas);
    setGroupedTableAreas(newGroupedTableAreas);

    // console.log(newTableAreas);
    // console.log(newGroupedTableAreas);
  };

  const calculateAreaStyle = (rowIndex: number, colIndex: number, areas: TableArea[], cellOriginalStyle: React.CSSProperties): React.CSSProperties => {
    let cellStyle: React.CSSProperties = {...cellOriginalStyle}; // Start with the original cell style

    function addBlendColors(baseColor: (string | any), overlayColor: string) {
      // 如果baseColor不存在或不是string，设为white
      if (!baseColor || typeof baseColor !== 'string') baseColor = 'white';
      cellStyle.background = `linear-gradient(${overlayColor}, ${overlayColor}), ${baseColor}`;
      cellStyle.backgroundBlendMode = 'multiply'; // Use multiply blend mode to mix colors
    }
    const addSingleAreaStyle = (area: TableArea, applyBlend: boolean = false) => {
      if (rowIndex >= area.startRow && rowIndex <= area.endRow && colIndex >= area.startCol && colIndex <= area.endCol) {
        if (area.lineStyle) {
          if (rowIndex === area.startRow) cellStyle.borderTop = area.lineStyle;
          if (rowIndex === area.endRow) cellStyle.borderBottom = area.lineStyle;
          if (colIndex === area.startCol) cellStyle.borderLeft = area.lineStyle;
          if (colIndex === area.endCol) cellStyle.borderRight = area.lineStyle;
        }
        if (area.background) {
          if (applyBlend) addBlendColors(cellStyle.background, area.background);
          else cellStyle.background = area.background;
        }
        if (area.id === focusedAreaId) {
          // cellStyle.background = 'yellow'; // 加深背景颜色
          addBlendColors(cellStyle.background, 'rgba(128, 128, 128, 0.4)');
        }
      }
    }
    areas.forEach(area => addSingleAreaStyle(area));
  
    if (selection) addSingleAreaStyle(selection, true);
    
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
      const [startRow, endRow, startCol, endCol] = subtable.data_area.map(v => v - 1);
      // 判断当前单元格是否在当前子表的范围内。
      if (rowIndex >= startRow && rowIndex <= endRow && colIndex >= startCol && colIndex <= endCol) {
        const isHeaderRow = subtable.header_rows.map(v => v - 1).includes(rowIndex);
        const isEntityCol = subtable.entity_col - 1 === colIndex;
        // 如果该单元格不是任何特殊列或行，且在子表范围内，它是一个数据单元格。
        if (!isHeaderRow && !isEntityCol) {
          return true;
        }
      }
    }
    return false;
  };

  const [selection, setSelection] = useState<TableArea | null>(null);
  const [isSelecting, setIsSelecting] = useState<boolean>(false);
  const [initialClick, setInitialClick] = useState<{ row: number, col: number } | null>(null);
  const [dragging, setDragging] = useState<boolean>(false);
  const [activeHandle, setActiveHandle] = useState<HandleId | null>(null);
  const [activeSheetIndex, setActiveSheetIndex] = useState<number>(0);
  const [resizingAreaId, setResizingAreaId] = useState<string | null>(null);
  const [focusedAreaId, setFocusedAreaId] = useState<string | null>(null);

  const tableScrollAreaRef = useRef<HTMLDivElement>(null);

  const selectionId: string = 'selection';

  const updateSelectionArea = (startRow: number, startCol: number, endRow: number, endCol: number, lineStyle?: string, background='rgba(173, 216, 230, 0.5)') => {
    // 暂时设置选区可以调整大小
    setSelection({ id: selectionId, startRow, startCol, endRow, endCol, lineStyle: lineStyle, background: background, resizable: true});
    // setSelection({ startRow, startCol, endRow, endCol, background: 'lightblue', lineStyle: '1px solid blue'});
  };

  const handleMouseDown = (rowIndex: number, colIndex: number) => {
    // console.log('Mouse down:', rowIndex, colIndex);
    setIsSelecting(true);
    setInitialClick({ row: rowIndex, col: colIndex });
    updateSelectionArea(rowIndex, colIndex, rowIndex, colIndex);
  };

  const handleMouseOver = (rowIndex: number, colIndex: number) => {
    // console.log('Mouse over:', rowIndex, colIndex);
    if (isSelecting && initialClick) {
      const startRow = Math.min(initialClick.row, rowIndex);
      const endRow = Math.max(initialClick.row, rowIndex);
      const startCol = Math.min(initialClick.col, colIndex);
      const endCol = Math.max(initialClick.col, colIndex);
      updateSelectionArea(startRow, startCol, endRow, endCol);
    }

    const calculateNewArea = (area: TableArea) : TableArea => {
      let { startRow, startCol, endRow, endCol } = area;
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
      return { ...area, startRow, startCol, endRow, endCol };
    }

    if (dragging && resizingAreaId && activeHandle) {
      if (resizingAreaId == selectionId) {
        setSelection(calculateNewArea(selection!));
      } else {
        const activeSheetName = excelData[activeSheetIndex]?.sheetName;
        setTableAreas(prevAreas => {
          const areas = [...prevAreas[activeSheetName]];
          const areaIndex = areas.findIndex(area => area.id === resizingAreaId);
          if (areaIndex !== -1) {
            const area = areas[areaIndex];
            areas[areaIndex] = calculateNewArea(area);
          }
          return { ...prevAreas, [activeSheetName]: areas };
        });
      }
    }
  };

  const handleMouseUp = () => {
    // console.log('Mouse up');
    setIsSelecting(false);
    setInitialClick(null);
    setDragging(false);
    setActiveHandle(null);
    setResizingAreaId(null);
    // TODO TableAreas向后端更新
    setFocusedAreaId(null);
  };

  const getResizeHandles = (rowIndex: number, colIndex: number, area: TableArea | null): { style: React.CSSProperties, handleId: HandleId, areaId: string }[] => {
    if (!area || !area.resizable) return []; // 如果区域不可调整大小或区域为null，则不返回任何手柄
    const { startRow, startCol, endRow, endCol, id } = area;
    const handles: { style: React.CSSProperties, handleId: HandleId, areaId: string }[] = [];
  
    if (rowIndex === startRow && colIndex === startCol) {
      handles.push({
        style: { top: '0', left: '0', cursor: 'nwse-resize', position: 'absolute', width: '10px', height: '10px' },
        handleId: 'top-left',
        areaId: id
      });
    }
    if (rowIndex === startRow && colIndex === endCol) {
      handles.push({
        style: { top: '0', right: '0', cursor: 'nesw-resize', position: 'absolute', width: '10px', height: '10px' },
        handleId: 'top-right',
        areaId: id
      });
    }
    if (rowIndex === endRow && colIndex === startCol) {
      handles.push({
        style: { bottom: '0', left: '0', cursor: 'nesw-resize', position: 'absolute', width: '10px', height: '10px' },
        handleId: 'bottom-left',
        areaId: id
      });
    }
    if (rowIndex === endRow && colIndex === endCol) {
      handles.push({
        style: { bottom: '0', right: '0', cursor: 'nwse-resize', position: 'absolute', width: '10px', height: '10px' },
        handleId: 'bottom-right',
        areaId: id
      });
    }
    return handles;
  };
  
  const handleDragHandleMouseDown = (event: React.MouseEvent, handleId: HandleId, areaId?: string) => {
    event.stopPropagation(); // 阻止事件冒泡到单元格的MouseDown事件
    setDragging(true);
    setActiveHandle(handleId); // 设置当前激活的手柄
    setResizingAreaId(areaId); // 设置正在调整大小的区域ID
  };

  const scrollToCell = (row: number, col: number) => {
    setTimeout(() => {
      if (tableScrollAreaRef.current) {
        // 使用 startRow 和 startCol 来定位单元格
        const selector = `tr:nth-child(${row + 1}) > td:nth-child(${col + 2})`; // +1 因为行索引是从1开始的，+2 因为第一列是行号
        const element = tableScrollAreaRef.current.querySelector(selector);
        if (element) {
          // if ('scrollIntoViewIfNeeded' in element)
          //   element.scrollIntoViewIfNeeded({ block: 'center' }); // 避免其他区域的滚动，但并非所有浏览器都支持
          // else
            element.scrollIntoView({ behavior: 'auto', block: 'center' }); // 将元素滚动到视图中心
        }
      }
    }, 10);
  };

  // const onGoToSource = (sourceInfo) => {
  //   console.log('Go to source:', sourceInfo);
  //   // 检查是否需要加载新文件
  //   // TODO 这样实际上用户体验不好，因为无法回溯，AuditInfo也可能遮挡单元格。也许弹出新窗口更好
  //   // TODO 目前没有更改上层Breadcrumb处显示的文件名
  //   // TODO 更新文件和查找sheet异步进行，可能导致sheet未找到
  //   if (filename !== sourceInfo.src_file_name) {
  //     setFilename(sourceInfo.src_file_name);  // 更新filename，触发重新加载
  //   }

  //   // 查找对应的sheet index
  //   const sheetIndex = excelData.findIndex(sheet => sheet.sheetName === sourceInfo.src_page);
  //   if (sheetIndex !== -1) {
  //     setActiveSheetIndex(sheetIndex);

  //     // 计算选区
  //     const startRow = sourceInfo.src_row - 1; // 转换为0-based index
  //     const startCol = sourceInfo.src_col - 1; // 转换为0-based index
  //     updateSelectionArea(startRow, startCol, startRow, startCol, 'rgba(255, 240, 50, 0.6)'); // 高亮为黄色半透明
  //     scrollToCell(startRow, startCol);
  //   } else {
  //     console.error('Sheet not found:', sourceInfo.src_page);
  //   }
  // };

  const [tableMinWidth, setTableMinWidth] = useState(500);
  const [colNum, setColNum] = useState(0);
  // 当工作表切换或数据变化时，重新计算最小宽度
  useEffect(() => {
    const minCellWidth = 60 // 假设单元格有最小平均宽度
    if (excelData.length > 0 && excelData[activeSheetIndex]) {
      setColNum(excelData[activeSheetIndex].rows.reduce((max, row) => Math.max(max, row.length), 0));
      setTableMinWidth(colNum * minCellWidth);
    }
  }, [excelData, activeSheetIndex]);

  const displayGroupedAreas = (groupedArea: GroupedTableArea, index: number) => {
    return (
      <div key={groupedArea.groupTitle + index}>
        <li style={{marginTop: '20px', marginBottom: '20px'}}>
        <Accordion className="AccordionRoot" type="single" collapsible>
        <AccordionItem className="AccordionItem" value="item-1">
        <AccordionTrigger>
          <Badge variant='secondary' style={{ fontSize: '16px' }}>
            {groupedArea.priority == 1 ? 'Global Extra Information' : `Subtable: ${groupedArea.groupTitle}`}
          </Badge>
        </AccordionTrigger>
        {groupedArea.areaUnits.map((unit, unit_idx) => (
          <AccordionContent key={unit_idx} style={{marginLeft: '20px'}}>
            <Label style={{marginRight: '10px'}}>{groupedArea.priority == 1 ? `${unit_idx + 1}. ${unit.label}` : `${unit.label}`}</Label>
            {
              unit.areas.map((area, idx) => (
                <span key={area.id}>
                  <Badge variant="outline" style={{ backgroundColor: 'rgba(255, 255, 255, 0.5)'}} className="text-sm">{ area.label }</Badge>
                  {/* 可以在这里更改不同信息的显示方式 */}
                  {/* table_extra_info 的 area priority 为 1 */}
                  {area.priority != 1 && <span style={{marginLeft: '10px'}}>{indexToChar(area.startCol)}{area.startRow + 1}:{indexToChar(area.endCol)}{area.endRow + 1}</span>}
                  <Button variant="secondary" className='h-8 w-8 px-0' style={{margin: '0 5px'}} onClick={() => {
                    setFocusedAreaId(area.id);
                    scrollToCell(area.startRow, area.startCol);
                  }}>
                    <Pencil1Icon className="h-4 w-4" />
                  </Button>
                  { area.id.endsWith('key') && <b>:&nbsp;</b> }
                </span>
              ))
            }
          </AccordionContent>
        ))}
        </AccordionItem>
        </Accordion>
        </li>
      </div>
    );
  };

  return (
    <div className="excel-reader-container justify-between items-center" onMouseUp={handleMouseUp} style={{ padding: '0px 10px', height: pageHeight, width: pageWidth }}>
      {/* <Card className="table-display justify-between items-center" style={{ border: '0px', padding: '15px' }}> */}
      { excelData.length > 0 ? <div>
        <Tabs defaultValue="0" value={activeSheetIndex.toString()}
          onValueChange={(activeKey) => {
            setActiveSheetIndex(parseInt(activeKey));
            setSelection(null);
        }}>
        {/* <Tabs defaultActiveKey="0" activeKey={activeSheetIndex.toString()}
          onChange={(activeKey) => {
            setActiveSheetIndex(parseInt(activeKey));
            setSelection(null);
        }}> */}
          <div className="overflow-x-auto light-scrollbar">
            <TabsList className="TabsList">
              {excelData.map((sheet, index) => (
                <TabsTrigger key={index} value={index.toString()} className="TabsTrigger">{sheet.sheetName}</TabsTrigger>
              ))}
            </TabsList>
          </div>
          {excelData.map((sheet, index) => (
            // <TabPane tab={sheet.sheetName} key={index}>
            // <TabsContent key={index} value={index.toString()} style={{ minWidth: tableMinWidth }}>
            <TabsContent key={index} value={index.toString()}>
              {/* 不用 ScrollArea */}
              <div className="overflow-x-auto light-scrollbar" ref={tableScrollAreaRef} style={{ float: 'left', height: pageHeight * 0.6, width: pageWidth, padding: '3px 15px'}}>
                <Table >
                  <TableHeader>
                    <TableRow>
                      {/* 左上角留空 */}
                      <TableCell className="text-muted-foreground" style={{ textAlign: 'center', width: '30px', backgroundColor: '#f9f9f9' }}>◢</TableCell> 
                      {/* {sheet.rows[0]?.map((_, colIndex) => ( */}
                      {Array.from({ length: colNum }).map((_, colIndex) => (
                        <TableCell key={colIndex} className="text-muted-foreground"
                          style={{ textAlign: 'center', backgroundColor: '#f9f9f9', borderBottom: '1px solid #bbb' }}
                        >
                          {indexToChar(colIndex)}
                        </TableCell>
                      ))}
                    </TableRow>
                  </TableHeader>
  
                  <TableBody
                    tabIndex={0} // 使组件可以接受焦点
                    onBlur={() => setSelection(null)} // 当焦点离开时重置选区
                  >
                    {sheet.rows.map((row, rowIndex) => {
                      if (row.length < colNum) {
                        // 补充空白单元格，以保证每行的单元格数量一致
                        const defaultStyle = { background: 'white', border: '1px solid #E5E7EB' };
                        const blankCells = Array.from({ length: colNum - row.length }).map(() => ({ value: null, style: defaultStyle }));
                        row = row.concat(blankCells);
                      }
                      return (
                        <TableRow key={rowIndex}>
                          {/* 行编号 */}
                          <TableCell className="text-muted-foreground" style={{ textAlign: 'center', backgroundColor: '#f9f9f9', borderRight: '1px solid #bbb'}}>
                            {rowIndex + 1}
                          </TableCell> 
                          {row.map((cell, colIndex) => {
                            // let cellBorderStyle = {};
                            let includePopover = true;
                            
                            if (quickData[sheet.sheetName]?.subtables) 
                              includePopover = isDataCell(rowIndex, colIndex, quickData[sheet.sheetName].subtables);
                            
                            const cellStyle = {
                              ...calculateAreaStyle(rowIndex, colIndex, tableAreas[sheet.sheetName] || [], cell?.style || {}),
                              position: 'relative' as 'relative', // 为了定位拖动手柄
                            };

                            const selectionHandles = getResizeHandles(rowIndex, colIndex, selection);
                            const areaHandles = tableAreas[sheet.sheetName]?.flatMap(area => 
                              getResizeHandles(rowIndex, colIndex, area)
                            ) || [];
                            // const valueDiv = <div className='overflow-x-auto h-full w-full light-scrollbar'>{cell.value}</div>;
    
                            return (
                              cell && <td
                                // className={`${dragging ? 'no-select' : ''}`}
                                className='no-select light-scrollbar overflow-x-auto' // 禁止选中文本
                                key={colIndex}
                                style={cellStyle}
                                colSpan={cell.colSpan}
                                rowSpan={cell.rowSpan}
                                onMouseDown={() => handleMouseDown(rowIndex, colIndex)}
                                onMouseOver={() => handleMouseOver(rowIndex, colIndex)}
                                onMouseUp={handleMouseUp}
                              >
                              { includePopover ?
                                <Popover>
                                  <PopoverTrigger>{ cell.value }</PopoverTrigger>
                                  <PopoverContent style={{width:'410px', height:'480px'}}
                                    onMouseDown={(e) => e.stopPropagation()} // 阻止事件冒泡到单元格的Mouse事件
                                    onMouseOver={(e) => e.stopPropagation()}
                                    onMouseUp={(e) => e.stopPropagation()}
                                  >
                                    <AuditInfo src={{
                                        src_file_name: filename,
                                        src_page: sheet.sheetName,
                                        src_row: rowIndex + 1,
                                        src_col: colIndex + 1,
                                      }}
                                      // onGoToSource={onGoToSource}
                                    />
                                  </PopoverContent>
                                </Popover>
                                : cell.value
                              }
                              {/* 只在非预览模式下显示拖动手柄 */}
                              { !previewMode && selectionHandles.concat(areaHandles).map((handle, index) => (
                                <div
                                  key={index}
                                  className="drag-handle"
                                  onMouseDown={(e) => handleDragHandleMouseDown(e, handle.handleId, handle.areaId)}
                                  style={handle.style}
                                />
                              ))}
                              </td>
                            );
                          })}
                        </TableRow>
                      );
                    })}
                  </TableBody>
                </Table>
              </div>
            {/* </TabPane> */}
            </TabsContent>
          ))}
        </Tabs>
      {/* </Card> */}
      { !previewMode && 
        <div className="table-areas-list" style={{ padding: '10px' }}>
          <h3><b>解析结果列表</b></h3>
          <ScrollArea style={{ float: 'left', height: pageHeight * 0.25, width: pageWidth, padding: '3px 15px' }}>
            <ul>
              {groupedTableAreas[excelData[activeSheetIndex]?.sheetName]?.map((groupedArea, index) => displayGroupedAreas(groupedArea, index))}
            </ul>
          </ScrollArea>
        </div>
      }
      </div> : <div style={{margin: '50px'}}><b>文件加载中...</b></div>
      }
    </div>
  );

};

export default ExcelReader;