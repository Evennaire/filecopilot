import * as React from "react";
import { useState, useEffect } from "react";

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



/* 缺接口：【表格中某一具体数据的来源和相关信息部分】
1.Source：来源图/pdf/xls视图等等
2.Relations：
2.1 formula：直接使用的公式，
2.2 reference：用到的提前录入的知识，
2.3 similar data：其它生成过的/解析过的文件中的相关数据 */
function AuditInfo() {
    return (
        <Tabs defaultValue="account" className="w-[300px] h-[400px] justify-between align-center">
            <TabsList>
                {/* 来源图片 */}
                <TabsTrigger value="source">Source</TabsTrigger>
                <TabsTrigger value="relations">Relations</TabsTrigger>
            </TabsList>
            <TabsContent value="source">
                <div style={{backgroundColor:"#64748B"}}>
                <img style={{width:'80%' ,margin:'10%'}} src={testpic}></img>
                </div>
                <Button variant="secondary" size="icon">
                    <CheckIcon className="h-4 w-4" />
                </Button>
            </TabsContent>
            <TabsContent value="relations">
                <Command>
                    <CommandList>
                        <CommandGroup heading="Formula">
                            <CommandItem>
                                <Input placeholder="B1+A4*C4"></Input>
                            </CommandItem>
                        </CommandGroup>
                        <CommandGroup heading="References">
                            <CommandItem className="justify-between">
                                <p style={{width:'60%'}}>1. Net profit = Profit for the year.</p>
                                <Badge variant="outline" style={{backgroundColor:'white'}}>Go to source</Badge>
                            </CommandItem>
                        </CommandGroup>
                        <CommandGroup heading="Similar Data">
                            <CommandItem className="justify-between">
                            1. xxx
                            <Badge variant="outline" style={{backgroundColor:'white'}}>Go to source</Badge>
                            </CommandItem>
                            <CommandItem className="justify-between">
                            2. xxxx
                            <Badge variant="outline" style={{backgroundColor:'white'}}>Go to source</Badge>
                            </CommandItem>
                        </CommandGroup>
                    </CommandList>
                </Command>
                <Button variant="secondary" size="icon">
                    <CheckIcon className="h-4 w-4" />
                </Button>
            </TabsContent>
        </Tabs>
    );
}
export default AuditInfo;