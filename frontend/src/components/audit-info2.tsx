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

// import testpic from "@/api/testpic.png"

import config, { SrcInfo, truncateValue } from './utils';
import { ScrollArea } from "@radix-ui/react-scroll-area";

// import { LineChart } from "@mui/x-charts/LineChart";
import { LineChart, Line } from 'recharts';
import { BarChart, Bar} from 'recharts';
import { CartesianGrid, XAxis, YAxis, Tooltip, Legend, LabelList, Cell } from "recharts";
import SortableTree from 'react-sortable-tree';
import 'react-sortable-tree/style.css'; // This only needs to be imported once in your app
import FileExplorerTheme from 'react-sortable-tree-theme-minimal';

import ExcelReader from "@/components/excel-reader";
import FactorCard from "@/components/factor-card";
import CustomNodeRenderer from '@/components/custom-node-renderer';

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
    function convertFormulaToTreeData(formula) {
        let visuableCnt = 1; // 根节点一定可见
        function convertAstToTreeData(astNode, preOp=null, isRoot=false) {
            if (!astNode) return [];
            const opMap = {"+": "求和", "-": "作差", "*": "求积", "/": "求商", "^": "求幂"};
        
            let title = "";
            let factor = null;
            if (astNode.type === 'VAR') {
                // 直接使用变量名
                title = astNode.value;
                factor = formula.factors[title];
            } else if (astNode.type === 'OP') {
                // TODO 对于操作符，尝试构造一个表达式作为节点标题
                title = `${opMap[astNode.value]}中间值`;
            } else {
                // 其他类型（如数字），直接使用值
                title = astNode.value.toString();
            }
            
            // 只有 OP 类型的节点才有子节点
            const children = [];
            if (astNode.children) {
                astNode.children.forEach((child, index) => {
                    // 除了第一个子节点外，其他子节点都有前缀操作符
                    const op = index === 0 ? '=' : astNode.value;
                    children.push(convertAstToTreeData(child, op));
                });
            } else {
                // 处理非合并运算的子节点
                if (astNode.left) {
                    children.push(convertAstToTreeData(astNode.left, "="));
                }
                if (astNode.right) {
                    children.push(convertAstToTreeData(astNode.right, astNode.value));
                }
            }

            const expanded = isRoot; // 目前根节点默认展开
            if (expanded) visuableCnt += children.length;

            let subtitle = factor ? Object.values(factor.para.keys).join(' · ') : ' '; // 空格占位
            if (isRoot) {
                title = formula.formula.result; // 根节点显示等号左侧key
                subtitle = formula.evaluation.correct ? '公式验证通过' : `公式不成立，实际值为${formula.evaluation.left}`;
            }
            const key_name = truncateValue(title, 4, 3);
            // const value = factor ? truncateValue(factor.para.value, 5, 3) : ''
            const value = truncateValue(astNode.data);
        
            return {
                title: `${key_name}: ${value}`,
                subtitle,
                children,
                type: astNode.type, // 保留 type 属性以便在样式化时使用
                expanded,
                factor,
                preOp,
                isRoot,
            };
        }

        return { "tree": convertAstToTreeData(formula.evaluation.ast, null, true), "initVisuableNum": visuableCnt };
    }

    const FormulaTree = ({ formula }) => {
        // 获得 treeData 和 node_cnt
        const { tree, initVisuableNum } = convertFormulaToTreeData(formula);
        const [treeData, setTreeData] = useState([tree]);
        const [visuableNum, setVisuableNum] = useState(initVisuableNum);

        const getNodeProps = ({ node, path }) => ({
            style: {
                // boxShadow: node.type === 'VAR' ? '0 0 5px blue' : 'none',
                color: node.type === 'OP'
                    ? node.isRoot
                        ? formula.evaluation.correct
                            ? 'green'
                            : 'red'
                        : '#0074D9' // blue
                    : 'black',
                // background: node.children && node.children.length > 0 ? 'lightgray' : 'none',
                // width: node.type === 'OP' ? '100px' : 'auto',
            },
        });

        const rowHeight = 84; // default height is 62
        function getContainerHeight() {
            const offset = 25;
            const nodeMargin = 0; // 节点间距
            const height = rowHeight * visuableNum + nodeMargin * (visuableNum - 1) + offset;
            return height;
        }

        function onVisibilityToggle({ treeData, node, expanded }) {
            // 计算可见节点数的变化
            const nodeCnt = (node.children || []).length;
            const change = expanded ? nodeCnt : -nodeCnt;
            setVisuableNum(visuableNum + change);
        }
    
        return (
            <div style={{ height: `${getContainerHeight()}px`, minHeight: '150px', overflow: 'auto' }}>
                <SortableTree
                    treeData={treeData}
                    onChange={setTreeData}
                    canDrag={false} // 不需要拖拽功能
                    rowHeight={rowHeight} // default height is 62
                    scaffoldBlockPxWidth={24} // default is 44
                    onVisibilityToggle={onVisibilityToggle}
                    // style={{ height: 'auto' }}
                    // theme={FileExplorerTheme}
                    generateNodeProps={getNodeProps}
                    nodeContentRenderer={CustomNodeRenderer} // 使用自定义节点渲染器
                />
            </div>
        );
    };

    return (
        <Tabs defaultValue="paras" className="w-[375px] h-[400px] justify-between align-center">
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
                            <CommandList className="max-h-[410px]">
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
                            <CommandList className="max-h-[410px]">

                                {/* <MyTreeComponent /> */}
                                {formulas.map((formula: any, index: number) => (
                                    <CommandGroup key={index} heading={ <b>Formula {index + 1} </b>}> 
                                    
                                        <div>
                                            {/* <CommandItem >
                                                <small className="text-sm font-medium leading-none">{ formula.formula.str }</small>
                                            </CommandItem> */}

                                            <FormulaTree formula={formula} />

                                            {/* { factorCards(formula.factors) } */}
                                            {/* { Object.entries(formula.factors).map(([key, data]: [string, any]) => <FactorCard title={key} factor={data} />)} */}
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
                            <CommandList className="max-h-[410px]">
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
                                            {/* <CommandItem >
                                                <small className="text-sm font-medium leading-none">{ trend.trend.keys.join(', ') }</small>
                                            </CommandItem> */}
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

                                            </div>
                                            {/* {factorCards(trend.related_data)} */}
                                            { Object.entries(trend.related_data).map(([key, data]: [string, any]) => {
                                                if (!data) return null;
                                                return (<FactorCard key={key} title={key} factor={data[0]} />);
                                            })}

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
                            <CommandList className="max-h-[410px]">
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