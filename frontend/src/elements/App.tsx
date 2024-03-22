import * as React from "react"
import { Button } from "@/components/ui/button"
import {
  Card,
  CardContent,
  CardFooter,
  CardDescription,
  CardHeader,
  CardTitle,
} from "@/components/ui/card"
import { useState } from "react"

import {
  DropdownMenu,
  DropdownMenuContent,
  DropdownMenuItem,
  DropdownMenuLabel,
  DropdownMenuSeparator,
  DropdownMenuTrigger,
} from "@/components/ui/dropdown-menu"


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



import { useReactTable } from '@tanstack/react-table'
import io from 'socket.io-client';

function UserMessage({ message }) {
  const cardStyle = {
    marginTop: '10px',
    border: '1px solid #CBD5E1',
    borderBottomRightRadius: message.role === 'user' ? '0px' : '10px',
    borderBottomLeftRadius: message.role === 'assistant' ? '0px' : '10px',
    backgroundColor: message.role === 'user' ? '#F1F5F9' : '#FFFFFF',
    boxShadow: '0 0 0 0',
  };

  return (
    <Card style={cardStyle}>
      <p style={{ margin: '10px' }}>{message.content}</p>
    </Card>
  );
}


function App(): JSX.Element {

  const [showReview, setShowReview] = React.useState(false);

  // 点击表格中的 "accounting" 单元格时，显示新的界面
  const handleTableCellClick = () => {
    setShowReview(prevState => !prevState); // 切换状态的值
  };

  const [open, setOpen] = React.useState(false)

  const [messages, setMessages] = useState([
    { content: 'Hi! Could you help me do something?', role: 'user' },
    { content: 'Sure! What do you want me to do?', role: 'assistant' },
    { content: 'Could you tell me what’s today’s accounting report talking about?', role: 'user' },
  ]);

  // 处理用户发送消息的函数
  const sendMessage = (content, role) => {
    const newMessage = { content, role };
    setMessages([...messages, newMessage]);

    //socket
    
  };


  const invoices = [
    {
      invoice: "Today's accounting report",

    },
    {
      invoice: "Today's accounting report",

    },
    {
      invoice: "Today's accounting report",

    },
    {
      invoice: "Today's accounting report",

    },
    {
      invoice: "Today's accounting report",

    },
    {
      invoice: "Today's accounting report",

    },
    {
      invoice: "Today's accounting report",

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
      <Card style={{ float: 'left', width: '240px', height: '680px' }}>
        <CardHeader>
          <CardTitle>Filemind</CardTitle>
        </CardHeader>

        <Command>
          <CommandList>
            <CommandGroup heading="General">
              <CommandItem>Dashboard</CommandItem>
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

        <div className="Dashboard" style={{  }}>
          <ResizablePanelGroup direction="horizontal" style={{ float: 'left', width: '930px', height: '700px' }}>
            <ResizablePanel className="py-2" style={{ float: 'left', width: '800px' }}>
              <div className=" items-center justify-center p-6">
                <Table>
                  <TableCaption>A list of your tasks</TableCaption>
                  <TableHeader>
                    <TableRow>
                      <TableHead className="w-[100px]">Name</TableHead>
                      <TableHead className="w-[100px]">Action</TableHead>


                    </TableRow>
                  </TableHeader>
                  <TableBody>
                    {invoices.map((invoice) => (
                      <TableRow key={invoice.invoice} style={{backgroundColor:'#F1F5F9',borderRadius:'80px'}} >
                        <TableCell className="font-medium" style={{width:'300px'}}>{invoice.invoice}</TableCell>
                        <TableCell className="font-medium">
                        <Button  onClick={() => handleTableCellClick()} style={{height:'20px'}}>audit</Button>
                        </TableCell>
                       
                        {/* <TableCell>{invoice.paymentStatus}</TableCell>
                    <TableCell>{invoice.paymentMethod}</TableCell>
                    <TableCell className="text-right">{invoice.totalAmount}</TableCell> */}
                      </TableRow>
                    ))}
                  </TableBody>

                </Table>
              </div>

            </ResizablePanel>
            <ResizableHandle withHandle />
            <ResizablePanel className="gap-2" defaultSize={35} style={{ padding: '10px' }}>
              <Card className="flex justify-between items-center" style={{ width: '300px' }}>
                <CardTitle style={{ margin: '10px', fontSize: '20px' }}>My Copilot</CardTitle>

              </Card>

              <div className='chat-area'>
                <div>
                  {messages.map((message, index) => (
                    <UserMessage key={index} message={message} />
                  ))}
                  <button onClick={() => sendMessage('test', 'user')}>发送用户消息</button>
                </div>

                <Card className='gap-3' style={{ marginTop: '10px', padding: '10px', border: '1px solid #CBD5E1', backgroundColor: '#FFFFFF', boxShadow: '0 0 0 0' }}>
                  <div className='process-part flex gap-2'>

                    <div style={{ margin: '10px' }}>
                      <CardTitle style={{ margin: '10px', fontSize: '20px', fontFamily: 'Inter, sans-serif' }}>Graph database query completed.</CardTitle>
                      <CardDescription>Show More</CardDescription>
                    </div>
                  </div>
                  <div className="gap-10">
                    <p style={{ margin: '6px' }}>Here is your result.</p>
                    <Card className="flex justify-between" style={{ margin: '6px', padding: '10px', borderRadius: '6px', backgroundColor: '#F1F5F9', border: '1px solid #CBD5E1' }}>
                      <CardDescription>Today's report</CardDescription>
                      <div className='flex gap-1'>

                      </div>

                    </Card>
                    <p style={{ margin: '6px' }}>Do you want to save it in your task?</p>
                    <div className="button-container flex gap-2 px-2 py-2" >
                      <Button style={{ paddingTop: '3px', paddingBottom: '3px', border: '1px solid #E2E8F0', backgroundColor: '#FFFFFF', color: '#0F172A' }}>Cancel</Button>
                      <Button style={{ paddingTop: '3px', paddingBottom: '3px' }}>Yes</Button>
                    </div>
                  </div>
                </Card>

              </div>


            </ResizablePanel>
          </ResizablePanelGroup>

        </div>) : (
        <div className="audit-page justify-between items-center" style={{ float: 'left', width: '900px', height: '700px' }}>
          <Button onClick={() => handleTableCellClick()}>back to main page</Button>
          <Table>
          <TableCaption>这是一个例子列表,只有一行</TableCaption>
            
            <TableBody>
              <TableRow>
                <TableCell className="font-medium"><DropdownMenu>
                <DropdownMenuTrigger>Name</DropdownMenuTrigger>
                <DropdownMenuContent><DropdownMenuLabel>Source</DropdownMenuLabel></DropdownMenuContent>
                  </DropdownMenu></TableCell>
                <TableCell><DropdownMenu>
                <DropdownMenuTrigger>Paid</DropdownMenuTrigger>
                <DropdownMenuContent><DropdownMenuLabel>Source</DropdownMenuLabel></DropdownMenuContent>
                  </DropdownMenu></TableCell>
                <TableCell>
                <DropdownMenu>
                <DropdownMenuTrigger>Credit Card</DropdownMenuTrigger>
                <DropdownMenuContent><DropdownMenuLabel>Source</DropdownMenuLabel></DropdownMenuContent>
                  </DropdownMenu>
                  </TableCell>
                <TableCell className="text-right">
                <DropdownMenu>
  <DropdownMenuTrigger>$250.00</DropdownMenuTrigger>
  <DropdownMenuContent>
    <DropdownMenuLabel>Source</DropdownMenuLabel>
    <DropdownMenuSeparator />
    <DropdownMenuItem>source pic</DropdownMenuItem>
  </DropdownMenuContent>
</DropdownMenu>

                 </TableCell>
              </TableRow>
            </TableBody>
          </Table>
        </div>

      )}
    </main>
  )
}

export default App
