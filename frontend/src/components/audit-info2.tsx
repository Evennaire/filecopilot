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

import testpic from "@/api/testpic.png"

import config from './utils';
import { ScrollArea } from "@radix-ui/react-scroll-area";


export interface SrcInfo {
    src_file_name: string;
    src_file_path?: string;
    src_page: string;
    src_row: number;
    src_col: number;
}

function AuditInfo({ src }: { src: SrcInfo }) {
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
                                <CommandGroup key={0} heading={`Info`}>
                                    <CommandItem >
                                        <small className="text-sm font-medium leading-none">{ JSON.stringify(para.keys) }</small>
                                    </CommandItem>
                                    <CommandItem >
                                        <small className="text-sm font-medium leading-none">{ `值：${para.value}` }</small>
                                    </CommandItem>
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
                                    <CommandGroup key={index} heading={`Formula ${index + 1}`}> 
                                    
                                        <div>
                                            <CommandItem >
                                                {/* 如果 cellInfo.content.formulas 为空数组，则显示空白输入框 */}
                                                {/* <Input placeholder={cellInfo.content.formulas[0].formula}></Input> */}
                                                {/* <small className="text-sm font-medium leading-none">{cellInfo.content.formulas.length === 0 ? "N/A" : cellInfo.content.formulas[0].formula}</small> */}
                                                <small className="text-sm font-medium leading-none">{ formula.formula }</small>
                                            </CommandItem>
                                            {Object.entries(formula.factors).map(([key, factor]: [string, any]) => (
                                                factor && <Card key={key} style={{ margin: '5px', padding: '10px' }}>
                                                    <span>{key}: {factor.value}</span>
                                                    <small className="block text-gray-500">Details: {JSON.stringify(factor.para.keys)}</small>
                                                    <Badge variant="outline" style={{ backgroundColor: 'white' }}>Go to source</Badge>
                                                </Card>
                                            ))}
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
                                
                                {trends.map((trend: any, index: number) => (
                                    <CommandGroup key={index} heading={`Trend ${index + 1}: ${trend.trend.label}`}> 
                                    
                                        <div>
                                            <CommandItem >
                                                <small className="text-sm font-medium leading-none">{ trend.trend.keys.join(', ') }</small>
                                            </CommandItem>
                                            {Object.entries(trend.related_data).map(([key, data]: [string, any]) => (
                                                <Card key={key} style={{ margin: '5px', padding: '10px' }}>
                                                    <span>{key}: {data[0].value}</span>
                                                    <small className="block text-gray-500">Details: {JSON.stringify(data[0].para.keys)}</small>
                                                    <Badge variant="outline" style={{ backgroundColor: 'white' }}>Go to source</Badge>
                                                </Card>
                                            ))}
                                        </div>

                                    </CommandGroup>

                                ))}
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

                                <CommandGroup heading="Source Info">
                                    <CommandItem className="justify-between">
                                        Filename: {src.src_file_name}
                                    </CommandItem>
                                    <CommandItem className="justify-between">
                                        Row: {src.src_row}, Col: {src.src_col}
                                    </CommandItem>
                                </CommandGroup>
                                <CommandGroup heading="Grounding References">
                                    <CommandItem className="justify-between">
                                        <p style={{ width: '60%' }}>Example: Net profit = Profit for the year.</p>
                                        <Badge variant="outline" style={{ backgroundColor: 'white' }}>Go to source</Badge>
                                    </CommandItem>
                                </CommandGroup>
                            </CommandList>
                        </Command>
                        <div style={{ backgroundColor: "#64748B" }}>
                            <img style={{ width: '80%', margin: '5%' }} src={testpic}></img>
                        </div>
                    </TabsContent>
                </React.Fragment>
            )}
        </Tabs>
       
    );
}
export default AuditInfo;