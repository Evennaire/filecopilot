import * as React from "react"
import { useState, useEffect } from "react"

//shadcn组件
import {
  AlertDialog,
  AlertDialogAction,
  AlertDialogCancel,
  AlertDialogContent,
  AlertDialogDescription,
  AlertDialogFooter,
  AlertDialogHeader,
  AlertDialogTitle,
  AlertDialogTrigger,
} from "@/components/ui/alert-dialog"
import { Button } from "@/components/ui/button"
import { Badge } from "@/components/ui/badge"
import { PaperPlaneIcon, Pencil1Icon } from "@radix-ui/react-icons"

import { Separator } from "@/components/ui/separator"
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



//radix-icon
import { CaretUpIcon } from "@radix-ui/react-icons"
import { TrashIcon } from "@radix-ui/react-icons"
import { PaperPlaneIcon } from "@radix-ui/react-icons"
import { PlusIcon } from "@radix-ui/react-icons"






//自己的组件
//1.query过程可视化
import QueryCompleted from "@/components/process-visualization";
import Query1 from "@/components/process-2";
import AuditPage from "@/components/audit-page";
//2.rating
import Rating from "@/components/rating";
//3.taskbox
import TaskBox from "@/components/task-box";
//4.parsing-task-box
import ParsingTaskBox from "@/components/file-parsing";
//5.待上传
import Daishangchuan from "@/components/daishangchuan"




// import io from 'socket.io-client';
import axios from "axios"
import { set } from "date-fns"
import { useWebSocket } from "@/components/SocketContext"
import { setDatabaseName, getConfig } from '@/components/utils';
import { Select, SelectChangeEvent } from "@mui/material"

import ExcelReader from "@/components/excel-reader"
// import ExcelViewer from "@/components/excel-viewer"
// import ExcelRenderer from "@/components/excel-renderer"








function DatabasePage() {
  const baseURL = getConfig().baseURL;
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
        // const index = response.data['payload']['index']
        const index = getConfig().database_name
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
      alert("数据库连接失败！")
    }
  };

  useEffect(() => {
    // 组件挂载时发送 HTTP 请求获取数据库索引信息
    fetchDB();
  }, []);

  const setCurDb = async (dbIndex: string) => {
    try {
      setDatabaseName(dbIndex);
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
        await setCurDb(dbIndex);
        setCreateDb(false);
        updateFileList();
      }
    }
  };

  const handleDdChange = async (event: SelectChangeEvent) => {
    await setCurDb(event.target.value);
    updateFileList();
  }

  // Chatbot消息功能

  
 

  // socket
  const { socket_addMessageHandler, socket_removeMessageHandler, socket_sendMessage } = useWebSocket();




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
      const response = await axios.postForm(baseURL + '/uploadFile', { file: file, database_name: getConfig().database_name});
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

  const [showMeishangchuanLists, setShowMeishangchuanLists] = useState(true);

  // 上传并解析所有选中的文件
  const handleUpload = async () => {
    if (files.length > 0) {
      await Promise.all(files.map((file, index) => handleSingleFileUpload(file, index)));
      const fileNames = Array.from(files).map(file => file.name);
      socket_sendMessage('init_file', { local_paths: fileNames, database_name: getConfig().database_name });
      console.log('emit init_file')
      setShowMeishangchuanLists((prev) => !prev);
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
        console.log("progressData=", progressData);
        
        updateFileList();
        // alert('文件初始化完成！')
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

  const [refreshFlag, setRefreshFlag] = useState(false);

  const forceRefresh = () => {
    setRefreshFlag(prevFlag => !prevFlag); // 反转标识，触发组件重新渲染
  };

  const handleClearDB = async () => {
    const response = await axios.postForm(baseURL + '/clearDatabase', {database_name: getConfig().database_name});
    if (response.status == 200) {
      updateFileList();
      fetchDB();
      alert('数据库已清空！');
      forceRefresh(); // 强制刷新界面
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
    axios.postForm(baseURL + '/getFileList', {database_name: getConfig().database_name})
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
  }//更新一下强制刷新一下界面

  useEffect(() => {
    updateFileList();
  }, [])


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



  //responsible

  const [windowWidth, setWindowWidth] = useState(window.innerWidth);
  const [windowHeight, setWindowHeight] = useState(window.innerHeight);

  useEffect(() => {
    const handleResize = () => {
      setWindowWidth(window.innerWidth);
      setWindowHeight(window.innerHeight);
    };

    window.addEventListener('resize', handleResize);
    return () => window.removeEventListener('resize', handleResize);
  }, []);

  const panelGroupStyle = {
    width: windowWidth - 250, // For example, subtract 250px for a sidebar or other UI elements
    height: windowHeight // Subtract 100px assuming there's some top bar or padding
  };

  
  return (
    <main className="px-6 py-2 flex justify-between items-center">
        <div className="Dashboard">
          <div style={{ float: 'left', position: 'relative' }}>
            {/* 数据库 */}
              <div className="py-2" >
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
                <h4 className="scroll-m-20 text-xl font-semibold py-4">
                    {language === 'en' ? 'Tasks list' : '数据库列表'}
                  </h4>
                  <div className="space-y-2">
                    <div className="flex gap-3">
                    </div>
                    <Input type="file" id="choose_file" multiple onChange={handleFileChange} style={{ marginBottom: '10px', cursor: 'pointer' }} />

                  </div>
                  <div className="space-y-2">
                    {invoices.map((invoice) => (
                      <TaskBox
                        key={invoice.invoice}
                        invoice={invoice}
                        onItemClick={handleTableCellClick}
                      />
                    ))}
                  </div>

                  {/* {files.length > 0 ? (
                    <div className="py-2 space-y-2">
                      {files.map((file, index) => (
                        <Daishangchuan
                          index={index}
                          filename={file.name}
                          filesize={file.size}
                        />
                      ))}
                    </div>
                  ) : (
                    <div></div>
                  )}
                  {progress.map((msg, index) => {
                    // 尝试解析消息字符串为 JSON 对象
                    let progressData;
                    try {
                      progressData = JSON.parse(msg);
                    } catch (error) {
                      console.error('无法解析消息字符串为 JSON 对象:', error);
                      return null; // 解析失败时返回空元素
                    }

                    // 从 JSON 对象中获取 progress 属性的值
                    const progressValue = progressData.progress;
                    const progressInfo = progressData.message;

                    // 渲染上传文件ui
                    return (
                      <ParsingTaskBox
                        index={index}
                        progressInfo={progressInfo}
                        progressValue={progressValue}
                      />
                    );
                  })}
 */}
 {showMeishangchuanLists ? (
        <div className="py-2 space-y-2">
          {files.length > 0 &&
            files.map((file, index) => (
              <Daishangchuan
                key={index}
                index={index}
                filename={file.name}
                filesize={file.size}
              />
            ))}
        </div>
      ) : (
        <div className="py-2 space-y-2"></div>
      )}
      {!showMeishangchuanLists &&
        progress.map((msg, index) => {
          // 尝试解析消息字符串为 JSON 对象
          let progressData;
          try {
            progressData = JSON.parse(msg);
          } catch (error) {
            console.error('无法解析消息字符串为 JSON 对象:', error);
            return null; // 解析失败时返回空元素
          }

          // 从 JSON 对象中获取 progress 属性的值
          const progressValue = progressData.progress;
          const progressInfo = progressData.message;

          // 渲染上传文件ui
          return (
            <ParsingTaskBox
              key={index}
              index={index}
              progressInfo={progressInfo}
              progressValue={progressValue}
            />
          );
        })}
      

                  <div className="button-area space-y-2" style={{ padding: '10px 0', borderTop: '1px solid #e2e8f0' }}>
                    {/* <Button variant="outline" id="button_cleardb" onClick={handleClearDB} style={{ color: '#dd524c', width: '100%' }}>
                      <TrashIcon /> 清空数据库
                    </Button> */}
                    {/* <Button variant="destructive" id="button_cleardb" onClick={handleClearDB} style={{  width: '100%' }}>
                      <TrashIcon /> 清空数据库
                    </Button> */}
                    <Button id="button_initdb" style={{ width: '100%' }} onClick={handleUpload}>
                        上传已选文件</Button>
                    <AlertDialog>
                      <AlertDialogTrigger asChild>
                        <Button variant="destructive" id="button_cleardb" style={{ width: '100%' }}>
                          <TrashIcon /> 清空数据库
                        </Button>
                      </AlertDialogTrigger>
                      <AlertDialogContent>
                        <AlertDialogHeader>
                          <AlertDialogTitle>你确定要清空数据库吗?</AlertDialogTitle>
                          <AlertDialogDescription>
                            该操作不能撤回，您之前上传的所有文件内容会被从数据库中永久性移除。
                          </AlertDialogDescription>
                        </AlertDialogHeader>
                        <AlertDialogFooter>
                          <AlertDialogCancel>取消</AlertDialogCancel>
                          <AlertDialogAction onClick={handleClearDB}>确定</AlertDialogAction>
                        </AlertDialogFooter>
                      </AlertDialogContent>
                    </AlertDialog>
                </div>
                </div>

              </div>
          </div>

        </div>
    </main>
  )
}

export default DatabasePage
