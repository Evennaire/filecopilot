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

import testpic from "@/api/testpic.png"

import config from './utils';
import { ScrollArea } from "@radix-ui/react-scroll-area";



/* 缺接口：【表格中某一具体数据的来源和相关信息部分】
1.Source：来源图/pdf/xls视图等等
2.Relations：
2.1 formula：直接使用的公式，
2.2 reference：用到的提前录入的知识，
2.3 similar data：其它生成过的/解析过的文件中的相关数据 */

function AuditInfo({ id }: { id: number }) {
    const { baseURL, database_name } = config;
    const [cellInfo, setCellInfo] = useState<any>(null);
    useEffect(() => {
        axios.get(baseURL + '/getDataById', {
            params: {
                id: id,
                database_name: database_name
            }
        })
            .catch(error => {
                if (axios.isAxiosError(error) && error.response && error.response.status === 404) {
                    // 返回一个新的Promise，以便可以使用.then()处理它
                    return axios.get(`${baseURL}/getDataById`, {
                        params: { id: 0, database_name: database_name } // 使用默认 id: 0
                    });
                }
                // 其他错误，则抛出错误让后续的.catch()处理
                return Promise.reject(error);
            })
            .then((response) => {
                const res = response.data['payload'];
                console.log("Cell info:");
                console.log(res);
                setCellInfo(res);
            })
    }, []);


    return (
        
        <Tabs defaultValue="account" className="w-[300px] h-[400px] justify-between align-center">
            {/* 确保在cellInfo初始化后使用 */}
            {cellInfo?.content && (
                <React.Fragment>
                    
                        <TabsList>
                            {/* 来源图片 */}
                            <TabsTrigger value="source">Source</TabsTrigger>
                            <TabsTrigger value="relations">Relations</TabsTrigger>
                        </TabsList>
                        <TabsContent value="source">
                            <div style={{ backgroundColor: "#64748B" }}>
                                <img style={{ width: '80%', margin: '10%' }} src={testpic}></img>
                            </div>
                            {/* <Button variant="secondary" size="icon">
                                <CheckIcon className="h-4 w-4" />
                            </Button> */}
                        </TabsContent>
                        <TabsContent value="relations">
                            <Command>
                                <CommandList>
                                    <CommandGroup heading="Formula">
                                        <CommandItem>

                                            {/* 如果 cellInfo.content.formulas 为空数组，则显示空白输入框 */}
                                            {/* <Input placeholder={cellInfo.content.formulas[0].formula}></Input> */}
                                            {/* <Input placeholder={cellInfo.content.formulas.length === 0 ? "" : cellInfo.content.formulas[0].formula}></Input>
                                 */}
                                            <small className="text-sm font-medium leading-none">{cellInfo.content.formulas.length === 0 ? "N/A" : cellInfo.content.formulas[0].formula}</small>

                                        </CommandItem>
                                    </CommandGroup>
                                    <CommandGroup heading="References">
                                        <CommandItem className="justify-between">
                                            <p style={{ width: '60%' }}>1. Net profit = Profit for the year.</p>
                                            <Badge variant="outline" style={{ backgroundColor: 'white' }}>Go to source</Badge>
                                        </CommandItem>
                                    </CommandGroup>
                                    <CommandGroup heading="Similar Data">
                                        <CommandItem className="justify-between">
                                            1. xxx
                                            <Badge variant="outline" style={{ backgroundColor: 'white' }}>Go to source</Badge>
                                        </CommandItem>
                                        <CommandItem className="justify-between">
                                            2. xxxx
                                            <Badge variant="outline" style={{ backgroundColor: 'white' }}>Go to source</Badge>
                                        </CommandItem>
                                    </CommandGroup>
                                </CommandList>
                            </Command>
                            {/* <Button variant="secondary" size="icon">
                                <CheckIcon className="h-4 w-4" />
                            </Button> */}
                        </TabsContent>
                </React.Fragment>
            )}
        </Tabs>
       
    );
}
export default AuditInfo;