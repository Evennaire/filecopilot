import React, { useState, useEffect } from 'react';
import axios from 'axios';
import config from './utils';
import { Tabs } from 'antd';

interface ExcelData {
  sheetName: string;
  rows: { values: any, style: React.CSSProperties, colSpan?: number, rowSpan?: number }[][];
  merges: Array<{ startRow: number, startCol: number, endRow: number, endCol: number }>;
}

const { TabPane } = Tabs;

const ExcelReader = ({ filename }: { filename: string }) => {
  const [excelData, setExcelData] = useState<ExcelData[]>([]);
  const { baseURL } = config;

  useEffect(() => {
    fetchExcelFile();
  }, [filename]);

  const fetchExcelFile = async () => {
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
                    cellStyle.fontSize = `${cell.style.font.size}px`;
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
              
                let cellValue = cell.value instanceof Date ? 
                  // cell.value.toLocaleDateString() + ' ' + cell.value.toLocaleTimeString() :
                  cell.value.toLocaleDateString() :
                  cell.value;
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

  return (
    <div>
      <Tabs defaultActiveKey="0">
        {excelData.map((sheet, index) => (
          <TabPane tab={sheet.sheetName} key={index}>
            <table>
              <tbody>
                {sheet.rows.map((row, rowIndex) => (
                  <tr key={rowIndex}>
                    {row.map((cell, cellIndex) => (
                      cell && <td key={cellIndex} style={cell.style} colSpan={cell.colSpan} rowSpan={cell.rowSpan}>
                        {cell.values}
                      </td>
                    ))}
                  </tr>
                ))}
              </tbody>
            </table>
          </TabPane>
        ))}
      </Tabs>
    </div>
  );
};

export default ExcelReader;