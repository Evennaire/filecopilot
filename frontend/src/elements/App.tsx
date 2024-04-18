import * as React from "react"
import { useState, useEffect } from "react"

//shadcn组件
import { Button } from "@/components/ui/button"
import { Badge } from "@/components/ui/badge"
import { PaperPlaneIcon } from "@radix-ui/react-icons"

import {
  Card,
  CardContent,
  CardFooter,
  CardDescription,
  CardHeader,
  CardTitle,
} from "@/components/ui/card"
import { ScrollArea } from "@/components/ui/scroll-area"
import {
  Breadcrumb,
  BreadcrumbItem,
  BreadcrumbLink,
  BreadcrumbList,
  BreadcrumbPage,
  BreadcrumbSeparator,
} from "@/components/ui/breadcrumb"


import { CaretUpIcon } from "@radix-ui/react-icons"


import {
  ResizableHandle,
  ResizablePanel,
  ResizablePanelGroup,
} from "@/components/ui/resizable"

import { Input } from "@/components/ui/input"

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
  Table,
  TableBody,
  TableCaption,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from "@/components/ui/table"

//自己的组件
//1.query过程可视化
import QueryCompleted from "@/components/process-visualization";
import Query1 from "@/components/process-2";
import AuditPage from "@/components/audit-page";
//2.rating
import Rating from "@/components/rating";
//3.taskbox
import TaskBox from "@/components/task-box";


// import io from 'socket.io-client';
import axios from "axios"
import { set } from "date-fns"
import { useWebSocket } from "@/components/SocketContext"
import config from '@/components/utils';

import ExcelReader from "@/components/excel-reader"
// import ExcelViewer from "@/components/excel-viewer"
// import ExcelRenderer from "@/components/excel-renderer"

interface Message {
  content: string;
  role: string;
}


function UserMessage({ message }: { message: Message }) {
  const cardStyle = {
    marginTop: '10px',
    border: '1px solid #CBD5E1',
    borderRadius: '20px',
    borderBottomRightRadius: message.role === 'user' ? '0px' : '20px',
    borderBottomLeftRadius: message.role === 'assistant' ? '0px' : '20px',
    backgroundColor: message.role === 'user' ? '#F1F5F9' : '#FFFFFF',
    boxShadow: '0 0 0 0',
    
  };

  return (
    <div style={{width:'100%',height:'50px'}}>
    <Card style={cardStyle}>
      <p style={{ margin: '10px' }}>{message.content}</p>
    </Card>
    </div>
  );
}


function App(): JSX.Element {
  const { baseURL } = config;
  const [userInput, setUserInput] = useState("");

  const handleInputChange = (event: React.ChangeEvent<HTMLInputElement>) => {
    setUserInput(event.target.value); // 更新状态中的值
  };

  const [showReview, setShowReview] = React.useState(false);
  const [filename, setFilename] = React.useState(""); // 用于存储点击的文件名

  // 点击表格中的 "accounting" 单元格时，显示新的界面
  const handleTableCellClick = (invoice: any) => {
    // // 例子：获取表格核心数据
    // axios.get(baseURL + '/getTableDataByFilename', {
    //   params: {
    //     filename: "LS"
    //   },
    // })
    // .then((response) => {
    //   const res = response.data['payload'];
    //   console.log(res);
    // })
    // .finally(() => {
    //   // setSendingMessage(false); // 发送完成后恢复发送按钮
    // });
    setFilename(invoice.invoice);

    setShowReview(prevState => !prevState); // 切换状态的值
  };

  const [open, setOpen] = React.useState(false)

  const [messages, setMessages] = useState([
    { content: 'Hi! Could you help me do something?', role: 'user' },
    { content: 'Sure! What do you want me to do?', role: 'assistant' },
    { content: 'Could you tell me what’s today’s accounting report talking about?', role: 'user' },
  ]);

  const [sendingMessage, setSendingMessage] = useState(false);

  // socket
  const { socket_addMessageHandler, socket_removeMessageHandler, socket_sendMessage } = useWebSocket();
  
  // 处理用户发消息
  const sendMessage = () => {
    if (userInput.trim() !== "") {
      const newQuery = { content: userInput, role: 'user' };
      setUserInput("");
      setSendingMessage(true); // 发送消息时禁用发送按钮
      setMessages(messages => [...messages, newQuery]);

      // socket - 发送消息
      socket_sendMessage('chat_bot_query', userInput);

    //   axios.postForm(baseURL + '/queryAgent', {
    //     string: userInput.trim()
    //   })
    //     .then((response) => {
    //       const newResponse = { content: response.data['payload']['message'], role: 'assistant' };
    //       setMessages(messages => [...messages, newResponse]);
    //     })
    //     .finally(() => {
    //       setSendingMessage(false); // 发送完成后恢复发送按钮
    //     });
    }
  };
  
  // socket - 收消息
  useEffect(() => {
    // 定义处理接收消息的函数
    const handleMessage = message => {
      console.log("Received message:", message);
      const progressData = message.message;
      if (progressData.progress === 100){
        const newAnswer = { content: progressData.message, role: 'assistant' };
        setMessages(messages => [...messages, newAnswer]);
        setSendingMessage(false);
      } else {
        const newAnswer = { content: JSON.stringify(progressData), role: 'assistant' };
        setMessages(messages => [...messages, newAnswer]);
      }
    };

    const token = 'chat_bot_answer_progress';
    socket_addMessageHandler(token, handleMessage);

    return () => {
      socket_removeMessageHandler(token);
    };
  }, [socket_addMessageHandler, socket_removeMessageHandler]);


  

  const handleKeyDown = (event: React.KeyboardEvent<HTMLInputElement>) => {
    if (event.key === "Enter") {
      sendMessage(); // 按下回车，发送消息函数
    }
  };

  /* （不重要）缺接口：【已经操作过的文件列表】
  这个列表对应的ui是进入某一特定文件复核界面的入口，因此做demo可能需要把复核demo的文件放在这个列表里面 */
  const invoices = [
    {
      invoice: "LS",

    },
    {
      invoice: "YKY",

    },
    {
      invoice: "N/A",

    },
    {
      invoice: "N/A",

    },
    {
      invoice: "N/A",

    },
    {
      invoice: "N/A",

    },
    {
      invoice: "N/A",

    },
    {
      invoice: "N/A",

    },
    

  ]

  React.useEffect(() => {
    const down = (e: KeyboardEvent) => {
      if (e.key === "k" && (e.metaKey || e.ctrlKey)) {
        e.preventDefault()
        setOpen((open) => !open)
      }
    }
    document.addEventListener("keydown", down)
    return () => document.removeEventListener("keydown", down)
  }, [])

  return (
    <main className="px-6 py-2 flex justify-between items-center">
      <Card style={{ float: 'left', width: '240px', height: '650px' }}>
        <CardHeader>
          <CardTitle>Filemind</CardTitle>

        </CardHeader>

        <Command>
          <CommandList>
            <CommandGroup heading="General">
              <CommandItem>Home</CommandItem>
              {/* <CommandItem>Database</CommandItem> */}
            </CommandGroup>
            <CommandSeparator />
            <CommandGroup heading="Support">
              {/* <CommandItem>Help</CommandItem>
              <CommandItem>Settings</CommandItem> */}
            </CommandGroup>
          </CommandList>
        </Command>

      </Card>

      {!showReview ? (

        <div className="Dashboard" style={{ height: '660px' }}>
          <ResizablePanelGroup direction="horizontal" style={{ float: 'left', width: '930px', height: '660px' }}>
            <ResizablePanel className="py-2" style={{ float: 'left', width: '800px' }}>
              <div className=" items-center justify-center p-6">
                <h4 className="scroll-m-20 text-xl font-semibold tracking-tight py-4">
                  Tasks list
                </h4>
                <div className=" space-y-2">
                  {invoices.map((invoice) => (
                    <TaskBox
                      key={invoice.invoice}
                      invoice={invoice}
                      onItemClick={handleTableCellClick}
                    />
                  ))}
                </div>
              </div>

            </ResizablePanel>
            <ResizableHandle withHandle />

            <ResizablePanel className="gap-2" defaultSize={52} style={{ padding: '4px' }}>
              <Card className="flex justify-between items-center" style={{ width: '94%', marginLeft: '3%' }}>
                <h4 className="scroll-m-20 text-xl font-semibold tracking-tight px-4 py-4">My Copilot</h4>
              </Card>
              <ScrollArea className="h-[500px] rounded-md p-4">
                <div className='chat-area'>    
                    
                      {messages.map((message, index) => (
                        <UserMessage key={index} message={message} />
                      ))}
                      
                    {/* 缺接口：【过程可视化和展示部分1/2】
                    过程可视化查询/解析的不同阶段->可以显示不同的组件，
                    （下面的QueryCompleted是全部四个查询进程结束后的组件，
                    被注释掉的Query1是进程4进行中的组件（这个组件后面应该也会扩充到3个variant：前三个进程进行中的场景）
                    每个组件中的内容：
                    1.CardTitle中的文字指示当前进程
                    2.点最上面的小箭头可以看前面的进程
                    3.点每个可见进程下的show more可以查看 具体的查询/解析过程的内容（也需要接口，在component/process-title那个文件里）
                    目前的组件文案是数据查询的文案，不是表格解析/生成表格的文案，这个需要多写几个组件的variant去改，不过不确定不同场景的文案可不可以一并定义？
                     */}
                    <div style={{marginTop:'38px'}}>
                    <QueryCompleted invoice={invoices.length > 0 ? invoices[0] : null} handleTableCellClick={handleTableCellClick} />
                    {/* <Query1></Query1> */}
                    </div>
                     
                </div>
              </ScrollArea>

              <div className="send-area flex gap-2 py-2">
                <Input style={{ width: "85%", marginLeft: '10px' }} value={userInput} disabled={sendingMessage} onChange={handleInputChange} onKeyDown={handleKeyDown} placeholder="在此输入消息"></Input>
                <Button variant="secondary" size="icon" disabled={sendingMessage} onClick={() => sendMessage()}>
                  <PaperPlaneIcon className="h-4 w-4" />
                </Button>
              </div>

            </ResizablePanel>
          </ResizablePanelGroup>

        </div>) : (
        <div style={{ float: 'left', width: '900px', height: '660px' }}>
          <Button variant="outline" onClick={() => handleTableCellClick(filename)}>back to main page</Button>
          <Breadcrumb className="p-4">
            <BreadcrumbList>
              <BreadcrumbItem>
                <BreadcrumbLink onClick={() => handleTableCellClick(filename)} style={{ cursor: 'pointer' }}>Home</BreadcrumbLink>
              </BreadcrumbItem>
              <BreadcrumbSeparator />
              <BreadcrumbItem>
                <BreadcrumbLink href="/">{filename}</BreadcrumbLink>
              </BreadcrumbItem>
            </BreadcrumbList>
          </Breadcrumb>

          {/* <Button variant="outline" onClick={() => handleTableCellClick(filename)}>back to main page</Button> */}
          <ScrollArea style={{ float: 'left', width: '900px', height: '600px', border: '0px' }}>
            {/* <AuditPage filename={filename} /> */}
            <ExcelReader filename={filename} />
            {/* <ExcelViewer /> */}
            {/* <ExcelRenderer /> */}
          </ScrollArea>
        </div>
      )}
    </main>
  )
}

export default App
