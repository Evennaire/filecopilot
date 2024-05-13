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
import ExcelReader from "./excel-reader";

interface AuditInfoProps {
    src: SrcInfo;
    // onGoToSource?: (source: SrcInfo) => void;  // 父组件传入回调函数
}

function AuditInfo({ src }: AuditInfoProps) {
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

    return (
        <Tabs defaultValue="paras" className="w-[350px] h-[400px] justify-between align-center">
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
                            <CommandList>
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
                                
                                {/* {trends.map((trend: any, index: number) => (
                                    <CommandGroup key={index} heading={`Trend ${index + 1}`}> 
                                    
                                        <div>
                                            <CommandItem >
                                                <small className="text-sm font-medium leading-none">{ trend.trend.join(', ') }</small>
                                            </CommandItem>
                                            {Object.entries(trend.related_data).map(([key, data]: [string, any]) => (
                                                <Card key={key} style={{ margin: '5px', padding: '10px' }}>
                                                    <span>{key}: {data[0].value}</span>
                                                    <small className="block text-gray-500">Details: {JSON.stringify(data[0].keys)}</small>
                                                    <Badge variant="outline" style={{ backgroundColor: 'white' }}>Go to source</Badge>
                                                </Card>
                                            ))}
                                        </div>

                                    </CommandGroup>

                                ))} */}
                            </CommandList>
                        </Command>
                        {/* <Button variant="secondary" size="icon">
                            <CheckIcon className="h-4 w-4" />
                        </Button> */}
                    </TabsContent>
                    <TabsContent value="formulas">
                        <Command>
                            <CommandList>
                                {formulas.map((formula: any, index: number) => (
                                    <CommandGroup key={index} heading={ <b>Formula {index + 1} </b>}> 
                                    
                                        <div>
                                            <CommandItem >
                                                {/* 如果 cellInfo.content.formulas 为空数组，则显示空白输入框 */}
                                                {/* <Input placeholder={cellInfo.content.formulas[0].formula}></Input> */}
                                                {/* <small className="text-sm font-medium leading-none">{cellInfo.content.formulas.length === 0 ? "N/A" : cellInfo.content.formulas[0].formula}</small> */}
                                                <small className="text-sm font-medium leading-none">{ formula.formula }</small>
                                            </CommandItem>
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
                            <CommandList>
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
                            <CommandList>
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