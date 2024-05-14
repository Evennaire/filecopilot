// 靠src获取数据的 audit info 组件
import * as React from "react";
import { useState, useEffect } from "react";
import axios from "axios"

import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs"

import { Input } from "@/components/ui/input"
import { Button } from "@/components/ui/button"
import { Badge } from "@/components/ui/badge"

import { CheckIcon } from "@radix-ui/react-icons"

import {
    Command,
    CommandDialog,
    CommandEmpty,
    CommandGroup,
    CommandInput,
    CommandItem,
    CommandList,
    CommandSeparator,
    CommandShortcut,
} from "@/components/ui/command"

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
  

// import testpic from "@/api/testpic.png"

import config, { SrcInfo } from './utils';
import { ScrollArea } from "@radix-ui/react-scroll-area";

// import { LineChart } from "@mui/x-charts/LineChart";
import { LineChart, Line } from 'recharts';
import { BarChart, Bar} from 'recharts';
import { CartesianGrid, XAxis, YAxis, Tooltip, Legend, LabelList, Cell } from "recharts";
import SortableTree from 'react-sortable-tree';
import 'react-sortable-tree/style.css'; // This only needs to be imported once in your app
import FileExplorerTheme from 'react-sortable-tree-theme-minimal';

import ExcelReader from "./excel-reader";
import CustomNodeRenderer from './custom-node-renderer';

interface AuditInfoProps {
    src: SrcInfo;
    // onGoToSource?: (source: SrcInfo) => void;  // 父组件传入回调函数
}

function AuditInfo({ src }: AuditInfoProps) {
    // 使用react-sortable-tree时，会弹出大量关于findDOMNode的警告，这里进行覆盖
    useEffect(() => {
        const originalError = console.error.bind(console.error);
        console.error = (...args) => {
            if (args.some(arg => typeof arg === 'string' && arg.includes("findDOMNode"))) {
                console.log("Warning suppressed: findDOMNode is deprecated in StrictMode (used by react-sortable-tree)");
                return;
              }
            originalError(...args);
        };
      }, []);

    const { baseURL, database_name } = config;
    const [cellInfo, setCellInfo] = useState<any>(null);
    useEffect(() => {
        axios.post(`${baseURL}/getDataBySrc`, {src: src, database_name: database_name }, {
            headers: { 'Content-Type': 'application/json' }
        })
        .then((response) => {
            const res = response.data['payload'];
            console.log("Cell info:");
            console.log(res);
            setCellInfo(res);
        })
        .catch(error => {
            if (axios.isAxiosError(error) && error.response && error.response.status === 404) {
              // 404 错误处理，不进行任何操作
              console.log('No cell info found.');
              return Promise.resolve();
            }
            // 其他错误则继续传递
            // return Promise.reject(error);
        })
    }, []);

    if (!cellInfo) {
        return <p>Loading...</p>;
    }
    const { content } = cellInfo;
    const { formulas, trends, para } = content;

    // 如果是字符串，太长时截断
    function truncateValue(value: string | number | null, frontLength: number, backLength: number): any {
        if (!value) return "未知";
        if (typeof value === 'number') return value;
        if (value.length > frontLength + backLength) {
          return `${value.slice(0, frontLength)}...${value.slice(-backLength)}`;
        }
        return value;
      }

    const factorCards = (factors: any) => {
        return (
            <div>
                { Object.entries(factors).map(([key, data]: [string, any]) => {
                    if (!data) return null;
                    // 如果 data 为数组，则取第一个元素；如果data为对象，则直接使用
                    const factor = Array.isArray(data) ? data[0] : data;
                    
                    return (
                        <Card key={key} style={{ margin: '5px', padding: '10px' }}>
                            <span>{key}:</span>
                            <small className="block text-gray-500">
                                Value: <b>{ truncateValue(factor.para.value, 5, 3) }</b>
                            </small>

                            <small className="block text-gray-500">
                                Labels: &nbsp;
                                { Object.values(factor.para.keys).join(' · ')}
                                {/* { Object.entries(factor.para.keys).map(([label, value]: [string, string], index: number) => (
                                    // <Badge variant="outline" style={{ backgroundColor: '#dddddd', margin: '3px' }} className="text-xs" key={index}>{ value }</Badge>
                                    <span>&nbsp;<u>{ value }</u>&nbsp;</span>
                                ))} */}
                            </small>
                            {/* <Badge onClick={() => onGoToSource && onGoToSource(factor.src)}>Go to source</Badge> */}
                            <Dialog>
                            <DialogTrigger>
                                {/* <Badge variant="outline" style={{ backgroundColor: 'white' }}>查看详情</Badge> */}
                                <Badge variant="outline" className="link-badge">查看来源</Badge>
                            </DialogTrigger>
                            <DialogContent style={{ maxWidth: '640px', maxHeight: '500px' }}>
                                <DialogHeader>
                                    <DialogTitle>关联数据来源</DialogTitle>
                                </DialogHeader>
                                <ExcelReader
                                    initialFilename={factor.src.src_file_name}
                                    initialSrcInfo={factor.src}
                                    pageHeight={480}
                                    pageWidth={600}
                                    previewMode={true}
                                />
                            </DialogContent>
                        </Dialog>
                        </Card>
                    )}
                )}
            </div>
        );
    };

    const MyTreeComponent = () => {
        const [treeData, setTreeData] = useState([
            { title: 'Formula', children: [
                { title: 'Branch 1 (value: 20)', children: [
                    { title: 'Leaf (value: 30)', children: []}
                ]},
                { title: 'Branch 2 (value: 40)' }
            ]}
        ]);
      
        return (
            <div style={{ height: 200 }}>
                <SortableTree
                    treeData={treeData}
                    onChange={treeData => setTreeData(treeData)}
                />
            </div>
        );
    };

    // function convertAstToTreeData(astNode) {
    //     if (!astNode) return [];
    
    //     const { type, value, left, right } = astNode;
    //     const title = `${type === 'VAR' ? `"${value}"` : value}`;
    //     const children = [];
    
    //     if (left) {
    //         children.push(convertAstToTreeData(left));
    //     }
    //     if (right) {
    //         children.push(convertAstToTreeData(right));
    //     }
    
    //     return {
    //         title,
    //         children,
    //         expanded: true // 确保所有节点默认展开
    //     };
    // }

    // function convertAstToTreeData(astNode) {
    //     if (!astNode) return [];
    
    //     let title = "";
    //     if (astNode.type === 'VAR') {
    //         // 直接使用变量名
    //         title = `"${astNode.value}"`;
    //     } else if (astNode.type === 'OP') {
    //         // 对于操作符，我们试图使用中间变量或者构造一个表达式作为节点标题
    //         const leftValue = astNode.left ? (astNode.left.type === 'VAR' ? `"${astNode.left.value}"` : astNode.left.value) : "";
    //         const rightValue = astNode.right ? (astNode.right.type === 'VAR' ? `"${astNode.right.value}"` : astNode.right.value) : "";
    //         title = `${leftValue} ${astNode.value} ${rightValue}`;
    //     } else {
    //         // 其他类型（如数字），直接使用值
    //         title = astNode.value.toString();
    //     }
    
    //     const children = [];
    //     if (astNode.left) {
    //         children.push(convertAstToTreeData(astNode.left));
    //     }
    //     if (astNode.right) {
    //         children.push(convertAstToTreeData(astNode.right));
    //     }
    
    //     return {
    //         title,
    //         children
    //     };
    // }
    function convertAstToTreeData(astNode) {
        if (!astNode) return [];
    
        let title = "";
        if (astNode.type === 'VAR') {
            // 直接使用变量名
            title = astNode.value;
        } else if (astNode.type === 'OP') {
            // 对于操作符，我们尝试构造一个表达式作为节点标题
            title = astNode.value;
        } else {
            // 其他类型（如数字），直接使用值
            title = astNode.value.toString();
        }
    
        const children = [];
        if (astNode.children) {
            // 处理合并运算的子节点
            astNode.children.forEach(child => {
                children.push(convertAstToTreeData(child));
            });
        } else {
            // 处理非合并运算的子节点
            if (astNode.left) {
                children.push(convertAstToTreeData(astNode.left));
            }
            if (astNode.right) {
                children.push(convertAstToTreeData(astNode.right));
            }
        }
    
        return {
            title,
            children,
            type: astNode.type, // 保留 type 属性以便在样式化时使用
            expanded: true // 确保所有节点默认展开
        };
    }

    const FormulaTree = ({ formula }) => {
        const [treeData, setTreeData] = useState([convertAstToTreeData(formula.ast)]);

        const getNodeProps = ({ node, path }) => ({
            style: {
                boxShadow: node.type === 'VAR' ? '0 0 5px blue' : 'none',
                color: node.type === 'OP' ? 'red' : 'black',
                background: node.children && node.children.length > 0 ? 'lightgray' : 'none',
                width: node.type === 'OP' ? '100px' : 'auto',  // 设置操作符节点的宽度为100px
            },
            
        });
    
        return (
            <div style={{ height: '300px', minHeight: '150px', maxHeight: '600px', overflow: 'auto' }}>
                <SortableTree
                    treeData={treeData}
                    onChange={setTreeData}
                    // canDrag={false} // 如果不需要拖拽功能，设置为false
                    rowHeight={54} // default is 62
                    scaffoldBlockPxWidth={36} // default is 44
                    // style={{ height: 'auto' }}
                    // theme={FileExplorerTheme}
                    generateNodeProps={getNodeProps}
                    nodeContentRenderer={CustomNodeRenderer} // 使用自定义节点渲染器
                />
            </div>
        );
    };

    return (
        <Tabs defaultValue="paras" className="w-[365px] h-[400px] justify-between align-center">
            {/* 确保在cellInfo初始化后使用 */}
            {cellInfo?.content && (
                <React.Fragment>
                    <TabsList>
                        <TabsTrigger value="paras">属性</TabsTrigger>
                        <TabsTrigger value="formulas">公式</TabsTrigger>
                        <TabsTrigger value="trends">趋势</TabsTrigger>
                        <TabsTrigger value="source">来源</TabsTrigger>  {/* 含groundings? */}
                    </TabsList>
                    <TabsContent value="paras">
                        <Command>
                            <CommandList className="max-h-[400px]">
                                <CommandGroup key={0} heading={ <b>单元格值</b> } className="text-base">
                                    <CommandItem >
                                        
                                        <Badge className="text-sm">{ truncateValue(para.value, 6, 3) }</Badge>
                                    </CommandItem>
                                </CommandGroup>
                                <CommandGroup key={1} heading={ <b>Keys</b> }>
                                    { Object.entries(para.keys).map(([key, value]: [string, string], index: number) => (
                                        <CommandItem key={index}>
                                            <small className="text-sm font-medium leading-none">{ key }</small>：
                                            <Badge variant="outline" style={{ backgroundColor: 'white' }} className="text-sm">{ value }</Badge>
                                        </CommandItem>
                                    ))}
                                </CommandGroup>
                                <CommandGroup key={2} heading={ <b>Attributes</b> }>
                                    { Object.entries(para.attributes).map(([key, value]: [string, string], index: number) => (
                                        <CommandItem key={index}>
                                            <small className="text-sm font-medium leading-none">{ key }</small>：
                                            <Badge variant="outline" style={{ backgroundColor: 'white' }} className="text-sm">{ value }</Badge>
                                        </CommandItem>
                                    ))}
                                </CommandGroup>
                            </CommandList>
                        </Command>
                        {/* <Button variant="secondary" size="icon">
                            <CheckIcon className="h-4 w-4" />
                        </Button> */}
                    </TabsContent>
                    <TabsContent value="formulas">
                        <Command>
                            <CommandList className="max-h-[400px]">

                                {/* <MyTreeComponent /> */}
                                {formulas.map((formula: any, index: number) => (
                                    <CommandGroup key={index} heading={ <b>Formula {index + 1} </b>}> 
                                    
                                        <div>
                                            <CommandItem >
                                                <small className="text-sm font-medium leading-none">{ formula.formula.str }</small>
                                            </CommandItem>
                                            {/* <div style={{ height: 300 }}>
                                                <SortableTree
                                                treeData={formula.formula.ast}
                                                // onChange={treeData => setTreeData(treeData)}
                                                />
                                            </div> */}
                                            <FormulaTree formula={formula.formula} />
                                            {/* {Object.entries(formula.factors).map(([key, factor]: [string, any]) => (
                                                factor && <Card key={key} style={{ margin: '5px', padding: '10px' }}>
                                                    <span>{key}:</span>
                                                    <small className="block text-gray-500">Details: {JSON.stringify(factor.para.keys)}</small>
                                                    <Badge variant="outline" style={{ backgroundColor: 'white' }}>Go to source</Badge>
                                                </Card>
                                            ))} */}
                                            { factorCards(formula.factors) }
                                        </div>

                                    </CommandGroup>

                                ))}
                            </CommandList>
                            
                        </Command>
                        {/* <Button variant="secondary" size="icon">
                            <CheckIcon className="h-4 w-4" />
                        </Button> */}
                    </TabsContent>
                    <TabsContent value="trends">
                        <Command>
                            <CommandList className="max-h-[400px]">
                                {trends.map((trend: any, index: number) => {
                                    const trendData = Object.entries(trend.related_data).reduce((acc: any[], [key, data]: [string, any[]]) => {
                                            if (data.length > 0 && data[0].para) {
                                                acc.push({
                                                    name: key,
                                                    value: data[0].para.value ? data[0].para.value : '未知'
                                                });
                                            }
                                            return acc;
                                        }, []);
                                    const colors = ['#8884d8', '#82ca9d', '#ffc658', '#ff7300', '#d0ed57']; // 定义一个颜色数组
                                    return (
                                        <CommandGroup key={index} heading={
                                            <b>Trend {index + 1}: 不同 <span style={{ color:'#0074D9' }}>{trend.trend.label}</span> 的 <span style={{ color:'#0074D9' }}>{para.keys.行标题}-{para.keys.列标题}</span></b> 
                                        }>              
                                            <div>
                                                { ["时间", "时刻", "日", "日期", "年", "年份", "年度", "年月", "月", "月份", "季度", "周", "星期"].includes(trend.trend.label) ?
                                                    <LineChart 
                                                        width={320}
                                                        height={200}
                                                        margin={{ top: 30, right: 20, bottom: 0, left: 20 }}
                                                        data={trendData}
                                                    >
                                                        {/* <CartesianGrid strokeDasharray="3 3" /> */}
                                                        <XAxis dataKey="name" padding={{ left: 40, right: 40 }} fontSize={15} />
                                                        {/* <YAxis /> */}
                                                        <Tooltip wrapperStyle={{ padding: '5px', fontSize: '15px' }} />
                                                        {/* <Legend /> */}
                                                        <Line type="monotone" dataKey="value" stroke="#8884d8" strokeWidth={3} activeDot={{ r: 6 }}>
                                                            <LabelList dataKey="value" position="top" fontSize={13} fill="#666" />
                                                        </Line>
                                                    </LineChart> : 
                                                    <BarChart
                                                        width={320}
                                                        height={200}
                                                        margin={{ top: 30, right: 20, bottom: 0, left: 20 }}
                                                        data={trendData}
                                                    >
                                                        <XAxis dataKey="name" padding={{ left: 40, right: 40 }} fontSize={15} />
                                                        <Tooltip wrapperStyle={{ padding: '5px', fontSize: '15px' }} />
                                                        <Bar dataKey="value" barSize={40}>
                                                            { trendData.map((entry, index) => (
                                                                <Cell key={`cell-${index}`} fill={colors[index % colors.length]} />
                                                            ))}
                                                            <LabelList dataKey="value" position="top" fontSize={13} fill="#666" />
                                                        </Bar>
                                                    </BarChart>
                                                }

                                                {factorCards(trend.related_data)}
                                                {/* <CommandItem >
                                                    <small className="text-sm font-medium leading-none">{ trend.trend.keys.join(', ') }</small>
                                                </CommandItem> */}
                                            </div>                                        

                                        </CommandGroup>
                                    );
                                })}
                                {/* <CommandGroup heading="Factors">
                                    <CommandItem className="justify-between">
                                        <p style={{ width: '60%' }}>1. Net profit = Profit for the year.</p>
                                        <Badge variant="outline" style={{ backgroundColor: 'white' }}>Go to source</Badge>
                                    </CommandItem>
                                </CommandGroup> */}
                            </CommandList>
                        </Command>
                        {/* <Button variant="secondary" size="icon">
                            <CheckIcon className="h-4 w-4" />
                        </Button> */}
                    </TabsContent>

                    <TabsContent value="source">

                        {/* <Button variant="secondary" size="icon">
                            <CheckIcon className="h-4 w-4" />
                        </Button> */}
                        <Command>
                            <CommandList className="max-h-[400px]">
                                <CommandGroup heading={ <b>Source Info</b> }>
                                    <CommandItem className="justify-left">
                                        文件名： <b>{src.src_file_name}</b>
                                    </CommandItem>
                                    <CommandItem className="justify-left">
                                        表单名： <b>{src.src_page}</b>
                                    </CommandItem>
                                    <CommandItem className="justify-left">
                                        第 {src.src_row} 行，第 {src.src_col} 列
                                    </CommandItem>
                                </CommandGroup>
                                <CommandGroup heading={ <b>Grounding References</b> }>
                                    <CommandItem className="justify-between">
                                        <p style={{ width: '60%' }}>Example: Net profit = Profit for the year.</p>
                                        <Badge variant="outline" style={{ backgroundColor: 'white' }}>Go to source</Badge>
                                    </CommandItem>
                                </CommandGroup>
                            </CommandList>
                        </Command>
                        {/* <div style={{ backgroundColor: "#64748B" }}>
                            <img style={{ width: '80%', margin: '5%' }} src={testpic}></img>
                        </div> */}
                    </TabsContent>
                </React.Fragment>
            )}
        </Tabs>
       
    );
}
export default AuditInfo;