import * as React from "react"
import { useState, useEffect } from "react"

//shadcn组件
import { Button } from "@/components/ui/button"
import { Badge } from "@/components/ui/badge"
import { PaperPlaneIcon, Pencil1Icon } from "@radix-ui/react-icons"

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
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs"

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
import { Select, SelectChangeEvent } from "@mui/material"


interface Message {
  content: string;
  role: string;
  timestamp: string;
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
    padding: '10px 20px',
    display: 'flex',
    flexDirection: 'row',
    alignItems: 'center',
    maxWidth: '80%',

  };
  const textStyle = {
    flexGrow: 1,
    textAlign: message.role === 'user' ? 'right' : 'left',
  };
  const timeStyle = {
    fontSize: '0.75rem',
    color: '#4A5568',
    marginLeft: message.role === 'user' ? '0px' : '10px',
    marginRight: message.role === 'user' ? '10px' : '0px'
  };

  return (
    <div style={{ display: 'flex', justifyContent: message.role === 'user' ? 'flex-end' : 'flex-start' }}>
      <Card style={cardStyle}>
        <p>{message.content}</p>
        {/* <p style={timeStyle}>{new Date(message.timestamp).toLocaleTimeString()}</p> */}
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

  const [dbInput, setDbInput] = useState("");
  const [dbIndex, setDbIndex] = useState("");
  const [dbs, setDbs] = useState([]);
  const [createDb, setCreateDb] = useState(false);

  const handleDbCreate = (event: React.ChangeEvent<HTMLInputElement>) => {
    setDbInput(event.target.value);
  }

  const fetchDB = async () => {
    try {
      const response = await axios.postForm(baseURL + '/getDatabase', {});
      if (response.status == 200) {
        const index = response.data['payload']['index']
        const indexes = response.data['payload']['indexes']
        if (!indexes.includes(index)) {
          indexes.unshift(index)
        }
        console.log('获取数据库索引成功: ', indexes);
        setDbs(indexes);
        setDbIndex(index);
      }
    } catch (error) {
      console.error('Error fetching database index:', error);
    }
  };

  useEffect(() => {
    // 组件挂载时发送 HTTP 请求获取数据库索引信息
    fetchDB();
  }, []);

  const setCurDb = async (dbIndex: string) => {
    try {
      const response = await axios.postForm(baseURL + '/setDatabase', { index: dbIndex });
      if (response.status == 200) {
        console.log('设置数据库成功:', response.data['payload']['index']);
        setDbIndex(dbIndex);
      }
    } catch (error) {
      console.error('Error fetching database index:', error);
    }
  }

  const createNewDb = async () => {
    if (dbInput.trim() !== "") {
      const dbIndex = dbInput.trim()
      setDbInput("");
      if (dbs.includes(dbIndex)) {
        alert('数据库已存在！');
      }
      else {
        dbs.unshift(dbIndex);
        setCreateDb(true);
        setCurDb(dbIndex);
        setCreateDb(false);
      }
    }
  };

  const handleDdChange = (event: SelectChangeEvent) => {
    setCurDb(event.target.value);
  }

  // Chatbot消息功能

  const [messages, setMessages] = useState([
    /* { content: 'Hi! Could you help me do something?', role: 'user' },
    { content: 'Sure! What do you want me to do?', role: 'assistant' },
    { content: 'Could you tell me what’s today’s accounting report talking about?', role: 'user' },
   */]);

  const [sendingMessage, setSendingMessage] = useState(false);

  const handleKeyDown = (event: React.KeyboardEvent<HTMLInputElement>) => {
    if (event.key === "Enter") {
      sendMessage(); // 按下回车，发送消息函数
    }
  };

  // socket
  const { socket_addMessageHandler, socket_removeMessageHandler, socket_sendMessage } = useWebSocket();

  // 处理用户发消息
  const sendMessage = () => {
    if (userInput.trim() !== "") {
      const newQuery = { content: userInput, role: 'user'/* , timestamp: new Date().toISOString() */ };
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
      if (progressData.progress === 100) {
        const newAnswer = { content: progressData.message, role: 'assistant'/* , timestamp: new Date().toISOString() */ };
        setMessages(messages => [...messages, newAnswer]);
        setSendingMessage(false);
      } else {
        const answerTimestamp = new Date().toISOString();
        const newAnswer = { content: JSON.stringify(progressData), role: 'assistant'/* , timestamp: answerTimestamp  */ };
        setMessages(messages => [...messages, newAnswer]);
      }
    };

    const token = 'chat_bot_answer_progress';
    socket_addMessageHandler(token, handleMessage);

    return () => {
      socket_removeMessageHandler(token);
    };
  }, [socket_addMessageHandler, socket_removeMessageHandler]);



  // Init DB 初始化数据库功能
  const [files, setFiles] = useState([]);
  const [uploadingStatus, setUploadingStatus] = useState([]);
  const [progress, setProgress] = useState([]);

  // 处理文件选择
  const handleFileChange = (event) => {
    setFiles(Array.from(event.target.files));
    setUploadingStatus(Array.from(event.target.files).map(() => 'pending')); // 初始化上传状态为pending
  };


  // 上传文件并更新状态
  const handleSingleFileUpload = async (file, index) => {
    try {
      const response = await axios.postForm(baseURL + '/uploadFile', { file: file });
      const newStatus = [...uploadingStatus];
      if (response.status === 200) {
        newStatus[index] = 'success';
        console.log('文件上传成功:', response.data['message']);
      } else {
        newStatus[index] = 'error';
        console.error('文件上传失败:', response.data['message']);
      }
      setUploadingStatus(newStatus);
    } catch (error) {
      console.error('上传错误:', error);
      const newStatus = [...uploadingStatus];
      newStatus[index] = 'error';
      setUploadingStatus(newStatus);
    }
  };


  // 上传并解析所有选中的文件
  const handleUpload = async () => {
      if (files.length > 0) {
        await Promise.all(files.map((file, index) => handleSingleFileUpload(file, index)));
        const fileNames = Array.from(files).map(file => file.name);
        socket_sendMessage('init_file', { local_paths: fileNames });
        console.log('emit init_file')
      } else {
        alert('未选择文件！')
      }
  };

  useEffect(() => {
    // 定义处理接收消息的函数
    const handleMessage = message => {
      console.log("Received message:", message);
      const progressData = message.message;

      const updatedProgress = [...progress, JSON.stringify(progressData)];  // 更新特定文件的进度
      setProgress(updatedProgress);

      if (progressData.progress === 100) {
        console.log(progressData);
        updateFileList();
        alert('文件初始化完成！')
      } else {
        console.log(progressData);
      }
    };

    const token = 'init_file_progress';
    socket_addMessageHandler(token, handleMessage);

    return () => {
      socket_removeMessageHandler(token);
    };
  }, [socket_addMessageHandler, socket_removeMessageHandler]);


  const handleClearDB = async () => {
    const response = await axios.postForm(baseURL + '/clearDatabase', {});
    if (response.status == 200) {
      updateFileList();
      fetchDB();
      alert('数据库已清空！');
    }
  }


  /* （不重要）缺接口：【已经操作过的文件列表】
  这个列表对应的ui是进入某一特定文件复核界面的入口，因此做demo可能需要把复核demo的文件放在这个列表里面 */
  const [invoices, setInvoices] = useState([
    {
      invoice: "LS",
    },
    {
      invoice: "YKY",
    }
  ]);

  const updateFileList = () => {
    axios.postForm(baseURL + '/getFileList', {})
    .then((response) => {
      if (response.status === 200) {
        const file_list = response.data['payload']['list'];
        console.log('获取文件列表成功:', file_list.map(str => ({ invoice: str })));

        setInvoices([
          {
            invoice: "LS",
          },
          {
            invoice: "YKY",
          }, 
          ...file_list.map(str => ({ invoice: str }))]);

        console.log(invoices)
      } else {
          console.error('获取文件列表失败:', response.data['message']);
      }
    })
    .finally(() => {
    });
  }

  useEffect(() => {
    updateFileList();
  },[])


  useEffect(() => {
    const down = (e: KeyboardEvent) => {
      if (e.key === "k" && (e.metaKey || e.ctrlKey)) {
        e.preventDefault()
        setOpen((open) => !open)
      }
    }
    document.addEventListener("keydown", down)
    return () => document.removeEventListener("keydown", down)
  }, [])

  const [language, setLanguage] = useState('cn');  

  const handleLanguageChange = (newLanguage) => {
    setLanguage(newLanguage);
  };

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
            <CommandGroup heading={language === 'en' ? 'Language' : '语言'}>
              <Tabs defaultValue="cn" className="w-[400px]" onValueChange={handleLanguageChange}>
                <TabsList>
                  <TabsTrigger value="cn">CN</TabsTrigger>
                  <TabsTrigger value="en">EN</TabsTrigger>
                </TabsList>

              </Tabs>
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
                {language === 'en' ? 'Current DB' : '当前数据库'}
                </h4>
                <div className="space-y-2">
                  <div className="flex gap-3">
                    <select onChange={handleDdChange} value={dbIndex} style={{ width: '50%', height: '40px', padding: '0 10px', borderColor: '#CBD5E1', borderWidth: '1px', borderRadius: '4px' }}>
                        {dbs.map((database) => (
                        <option key={database} value={database}>{database}</option>
                         ))}
                    </select>
                    <Input style={{ width: "45%", marginLeft: '10px' }} value={dbInput} disabled={createDb} onChange={handleDbCreate} placeholder="新建数据库"></Input>
                    <Button variant="secondary" size="icon" disabled={createDb} onClick={() => createNewDb()}>
                      <Pencil1Icon className="h-4 w-4" />
                    </Button>
                  </div>
                </div>
                <h4 className="scroll-m-20 text-xl font-semibold tracking-tight py-4">
                {language === 'en' ? 'Tasks list' : '项目列表'}
                </h4>
                <div className="space-y-2">
                  <div className="flex gap-3">
                    <Button variant="outline" id="button_cleardb" onClick={handleClearDB}>清空数据库</Button>
                    <Button id="button_initdb" onClick={handleUpload}>上传文件</Button>
                  </div>
                  <Input type="file" id="choose_file" multiple onChange={handleFileChange} />
                  <div>
                    {files.length > 0 ? (
                      <div>
                        <h3>已选择的文件：</h3>
                        <ul>
                          {files.map((file, index) => (
                            <li key={index}>{file.name} - {file.size} bytes</li>
                          ))}
                        </ul>
                      </div>
                    ) : (
                      <p>没有选择文件</p>
                    )}
                  </div>

                </div>
                <div className=" space-y-2">
                  {invoices.map((invoice) => (
                    <TaskBox
                      key={invoice.invoice}
                      invoice={invoice}
                      onItemClick={handleTableCellClick}
                    />
                  ))}
                </div>

                <ul>
                  {progress.map((msg, index) => (
                    <li key={index}>{msg}</li>
                  ))}
                </ul>
              </div>

            </ResizablePanel>
            <ResizableHandle withHandle />

            <ResizablePanel className="gap-2" defaultSize={52} style={{ padding: '4px' }}>
              <Card className="flex justify-between items-center" style={{ width: '94%', marginLeft: '3%' }}>
                <h4 className="scroll-m-20 text-xl font-semibold tracking-tight px-4 py-4">My Copilot</h4>
              </Card>
              <ScrollArea className="h-[500px] rounded-md p-4">
                <div className='chat-area'>
                  <QueryCompleted invoice={invoices.length > 0 ? invoices[0] : null} handleTableCellClick={handleTableCellClick} />
                  {/* <Query1></Query1> */}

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
                  <div style={{ marginTop: '38px' }}>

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
            <AuditPage filename={filename} />
          </ScrollArea>
        </div>
      )}
    </main>
  )
}

export default App
