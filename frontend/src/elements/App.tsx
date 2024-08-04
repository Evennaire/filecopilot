import * as React from "react"
import { useState, useEffect, useRef, ChangeEvent } from "react"

//pages
import DatabasePage from "@/components/pages/database"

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
import { Avatar, AvatarFallback, AvatarImage } from "@/components/ui/avatar";


import { Button } from "@/components/ui/button"
import { Badge } from "@/components/ui/badge"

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
import {
  Popover,
  PopoverContent,
  PopoverTrigger,
} from "@/components/ui/popover"

import {
  Tooltip,
  TooltipContent,
  TooltipProvider,
  TooltipTrigger,
} from "@/components/ui/tooltip"

import {
  NavigationMenu,
  NavigationMenuContent,
  NavigationMenuIndicator,
  NavigationMenuItem,
  NavigationMenuLink,
  NavigationMenuList,
  NavigationMenuTrigger,
  NavigationMenuViewport,
} from "@/components/ui/navigation-menu"

import {
  DropdownMenu,
  DropdownMenuContent,
  DropdownMenuItem,
  DropdownMenuLabel,
  DropdownMenuSeparator,
  DropdownMenuTrigger,
} from "@/components/ui/dropdown-menu"

import {
  ToggleGroup,
  ToggleGroupItem,
} from "@/components/ui/toggle-group"
import { ClockIcon, Share1Icon, QuestionMarkIcon,FileTextIcon } from "@radix-ui/react-icons"
import { QuestionMarkCircledIcon } from "@radix-ui/react-icons"

import { Progress } from "@/components/ui/progress"






//radix-icon
import { ChevronUpIcon, ChevronDownIcon, Pencil1Icon, PaperPlaneIcon, PlusIcon, Link2Icon, TokensIcon, ShadowInnerIcon, HomeIcon, OpenInNewWindowIcon, CaretSortIcon } from "@radix-ui/react-icons"
import { TrashIcon, GearIcon, DotsHorizontalIcon } from "@radix-ui/react-icons"

import { Label } from "@/components/ui/label"
import { RadioGroup, RadioGroupItem } from "@/components/ui/radio-group"


//自定义组件
//1.query过程可视化
import QueryCompleted from "@/components/process-visualization";
import Query1 from "@/components/process-2";
// import AuditPage from "@/components/audit-page";
import ProcessTitle from "@/components/process-title"
//2.rating
// import Rating from "@/components/rating";
import RatingComponent from "@/components/answer-rating";
//3.taskbox
import TaskBox from "@/components/task-box";
//4.parsing-task-box
import ParsingTaskBox from "@/components/file-parsing";
//5.待上传
import Daishangchuan from "@/components/daishangchuan"
//
import icon from "@/components/pics/icon-test.png";
import ful from "@/components/pics/finish.png";

import CollapsibleCard from "@/components/collapsible-card";

// import io from 'socket.io-client';
import axios from "axios"
import { getTime, set } from "date-fns"
import { useWebSocket } from "@/components/SocketContext"
import { setDatabaseName, getConfig, SrcInfo } from '@/components/utils';
import { Select, SelectChangeEvent } from "@mui/material"
import ExcelReader from "@/components/excel-reader"
import useDisplayManager, { settingsConfig, DisplayOptions } from "@/components/display-manager"
import { ChevronsLeft, Target } from "lucide-react";
import { timeStamp } from "console";
// import ExcelViewer from "@/components/excel-viewer"
// import ExcelRenderer from "@/components/excel-renderer"

import useBehaviorRecorder from "@/components/behavior-recorder";



interface Message {
  content: string;
  role: "user" | "assistant" | "process" | "feedback";
  questionId: string;
  src?: SrcInfo[];

  progress?: number;
  stage?: any;
  variant?: string;
  result?: any;
  understanding?: any;
}

function DisplayList({contents}) {
  return contents !== undefined ? (
    <ul>
      {contents.map((item) => (
        // contents.length === 1 ?
        // <li key={item}>{item}</li>
        // :
        <li key={item} className="text-slate-400 text-sm" ><span> ▪ </span>{item}</li>
      ))}
    </ul>
  ) : null;
}

function App(): JSX.Element {
  //responsible

  const [windowWidth, setWindowWidth] = useState(window.innerWidth);
  const [windowHeight, setWindowHeight] = useState(window.innerHeight);

  useEffect(() => {
    const handleResize = () => {
      setWindowWidth(window.innerWidth);
      setWindowHeight(window.innerHeight);
    };
    // flexDirection: "row" as "row",
    // alignItems: "center",
    // /*  maxWidth: "75%", */
    // width: "100%",
    // ???TODO

    window.addEventListener('resize', handleResize);
    return () => window.removeEventListener('resize', handleResize);
  }, []);

  const { getDisplayMode, getDisplaySettings, checkCurrentDisplayMode, setDisplayMode, logDisplaySettings } = useDisplayManager();

  const [collapsedState, setCollapsedState] = useState({
    understanding: getDisplayMode('understanding'),
    process: getDisplayMode('process'),
    source: getDisplayMode('source'),
  });

  const reset_collapsedState = () => {
    setCollapsedState(()=> ({
      understanding: getDisplayMode('understanding'),
      process: getDisplayMode('process'),
      source: getDisplayMode('source'),
    }));
    console.log('resest collapsed state', JSON.stringify(collapsedState))
  }

  const toggleCollapse = (key) => {
    setCollapsedState((prevState) => {
      const newState = {
          ...prevState,
          [key]: prevState[key] === 1 ? 0 : 1,
      };
      recordClick(key, newState[key] === 1, newState[key]);
      return newState;
    });
  };


  function UserMessage({ message, handleSourceClick, handleRecord }: { message: Message; handleSourceClick: (srcItem: SrcInfo) => void, handleRecord: any }) {
    const style = {
      container: {
        display: 'flex',
        borderRadius: '0.375rem',
        border: '1px solid #CBD5E1',
        padding: '6px',
        backgroundColor: '#F1F5F9',

        fontSize: '0.875rem',
        boxShadow: '0 2px 4px rgba(0,0,0,0.1)',
      },
      invoiceNumber: {
        fontWeight: '500',
        width: '350px',

        overflow: 'hidden',
      },

      auditBadge: {
        cursor: 'pointer',
        backgroundColor: '#ffffff',
        fontWeight: '500',
      },
    };

    const cardStyle = {
      
      /* border: "1.8px solid #CBD5E1", */
      border:'0px solid #ffffff',
      
      /* borderRadius: "20px", */
      /* borderBottomRightRadius: message.role === "user" ? "0px" : "20px", */

      /* borderBottomLeftRadius: message.role === "assistant" ? "0px" : "20px", */
      backgroundColor: message.role === "user" ? "#f1f5f9" : "rgba(0,0,0,0)",

      //border: message.role === "user" ? "1px solid #f1f5f9" : "0px solid",

      /* backgroundColor: '#ffffff', */
      boxShadow: "0 0 0 0",
      padding: "10px 20px",

      
      /*  maxWidth: "75%", */
      

    };

    
    const { incrementClick } = useBehaviorRecorder();

    return (
      <div className='gap-2' style={{
        float:'left',
        width:windowWidth-260,
        backgroundColor: message.role === 'user' ? '#f1f5f9' : 'inherit',
        borderRadius:'10px'
      }} >

      <div className="mt-5" style={{ width:'20px',height:'20px',float:'left' }}>
        {message.role === 'assistant' && <img src={icon} style={{ width: '100%' }} />}
      </div>

      <div style={{width:windowWidth-280,float:'left'}}>
        
        <Card style={cardStyle}>
          <p className="font-semibold text-slate-400 text-sm">{message.role === 'user' ? 'user' : 'Copilot'}</p>
          <p className="text-sm">{message.content}</p>
          {/* {getDisplayMode('accuracy') === 1 && message.role === 'assistant' &&
            <p className="text-xs text-muted-foreground mt-2">
              <i>历史准确率：85% </i>
            </p>
          } */}
          {/* 只显示“查看来源”链接 */}
          {/* { getDisplayMode('dataSource') === 'file' && message.src && message.src.length > 0 && ( */}
          {/* {message.src && message.src.length > 0 && (
            <p className="text-xs text-muted-foreground mt-2" onClick={() => toggleCollapse('additionalInfo')} style={{ cursor: 'pointer' }}>
              {collapsedState.additionalInfo ? '隐藏来源' : '查看来源'}
            </p>
          )} */}
          {collapsedState.source !== 0 && message.src && message.src.length > 0 && (
            <div className="mt-1">
              <p className="text-xs text-muted-foreground mt-2" style={{ cursor: 'pointer' }}>
                {language === 'en' ? 'Source': '数据来源'}
              </p>
              <DisplayList contents={message.context}/>
              <ul>
                {message.src.map((srcItem, index) => (
                  message.src.findIndex(item => item.src_file_name === srcItem.src_file_name) === index && (
                    <div className="invoice-item items-center justify-between" style={style.container} key={index}>
                      <div style={style.invoiceNumber}>{srcItem.src_file_name}</div>
                      <div onClick={() => handleSourceClick(srcItem)}>
                        <OpenInNewWindowIcon className="h-4 w-4" />
                      </div>
                    </div>

                  )/* , Page: {srcItem.src_page}, Row: {srcItem.src_row}, Col: {srcItem.src_col} */
                ))}
              </ul>
            </div>

          )}
          { message.is_rated && message.is_rated === true && (message.role === 'assistant' &&
            <div className="flex mt-2" style={{ width: windowWidth, display:'flex', flexDirection: "column" }}>
              <div className="flex mt-2" style={{ width: windowWidth }}>
                
                <ToggleGroup size={"sm"} type="multiple" variant="outline" className="flex mt-2">
                    {/* 任务理解 圆形按钮 */}
                    <TooltipProvider>
                      <Tooltip>
                        <TooltipTrigger>
                          <ToggleGroupItem
                            value="understanding"
                            aria-label="Task Understanding"
                            className=""
                            onClick={() => toggleCollapse('understanding')}
                            style={{ borderRadius: '20px' }}
                          >
                            <QuestionMarkIcon className="h-4 w-4" />
                          </ToggleGroupItem>
                        </TooltipTrigger>
                        <TooltipContent>
                          <p>{language === 'en' ? 'Task Understanding' : '任务理解'}</p>
                        </TooltipContent>
                      </Tooltip>
                    </TooltipProvider>

                    
                    {/* 历史记录 圆形按钮 */}
                    <TooltipProvider>
                      <Tooltip>
                        <TooltipTrigger>
                          <ToggleGroupItem
                            value="process"
                            aria-label="process"
                            className=""
                            onClick={() => toggleCollapse('process')}
                            style={{ borderRadius: '20px' }}
                          >
                            <ClockIcon className="h-4 w-4" />
                          </ToggleGroupItem>
                        </TooltipTrigger>
                        <TooltipContent>
                          <p>{language === 'en' ? 'History' : '历史记录'}</p>
                        </TooltipContent>
                      </Tooltip>
                    </TooltipProvider>

                    {/* 文件来源 圆形按钮 */}
                    <TooltipProvider>
                      <Tooltip>
                        <TooltipTrigger>
                          <ToggleGroupItem
                            value="source"
                            aria-label="source"
                            className=""
                            
                            onClick={() => toggleCollapse('source')}

                            style={{ borderRadius: '20px' }}
                          >
                            <FileTextIcon className="h-4 w-4" />
                          </ToggleGroupItem>
                        </TooltipTrigger>
                        <TooltipContent>
                          <p>{language === 'en' ? 'Source' : '文件来源'}</p>
                        </TooltipContent>
                      </Tooltip>
                    </TooltipProvider>
                  
                  
                </ToggleGroup>
                {message.is_adopted ?
                (
                  <Button className="flex mt-3 ml-2" variant="secondary" style={{float:'right',border:'0px solid #5bb55d',height:'28px' }}>Finished</Button>
                )
                :
                ( <div>
                    <Button className="flex mt-3 ml-2" onClick={() => handleAdopt(false, message)} variant="secondary" style={{float:'right',border:'0px solid #5bb55d',height:'28px' }}>不采用</Button>
                    <Button className="flex mt-3 ml-2" onClick={() => handleAdopt(true, message)} variant='default' style={{float:'right',backgroundColor:'#5bb55d',border:'0px solid #5bb55d',height:'28px' }}>采用</Button>
                  </div>
                )
                }
              </div>
              <div>
                {message.is_adopted && !message.is_finished && <RatingComponent message={message} record_rating={recordRating} is_before={true}/>}
              </div>
            </div>
          )}

        </Card>
      </div>

      
    </div>

    );
  }


  const baseURL = getConfig().baseURL;
  const [userInput, setUserInput] = useState("");
  const handleInputChange = (event: React.ChangeEvent<HTMLInputElement>) => {
    setUserInput(event.target.value); // 更新状态中的值
  };

  /* ---复核--- */

  const [showReview, setShowReview] = React.useState(false);
  const [filename, setFilename] = React.useState(""); // 用于存储点击的文件名
  const [srcInfo, setSrcInfo] = React.useState<SrcInfo | null>(null);

  
  const { startQA, endQA, incrementClick } = useBehaviorRecorder();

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
    // TODO: 目前只有excel文件可复核
    if (invoice.invoice.endsWith('.xlsx') || invoice.invoice.endsWith('.xls'))
      setShowReview(prevState => !prevState); // 切换状态的值
    else
      console.log('暂不支持复核的文件类型');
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
        const index = getConfig().database_name;
        const indexes = response.data['payload']['indexes'].sort();
        if (!indexes.includes(index)) {
          indexes.unshift(index);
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
    // 组件初始化
    fetchDB();
    updateFileList();
    updateChatHistory();
    reset_collapsedState();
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
        updateChatHistory();
      }
    }
  };

  // const handleDbChange = async (event: SelectChangeEvent) => { // 用于mui的Select
  const handleDbChange = async (event: ChangeEvent<HTMLSelectElement>) => {
    await setCurDb(event.target.value);
    updateFileList();
    updateChatHistory();
  }

  // Chatbot消息功能
  
  // const [questionId, setQuestionId] = useState<string>("");
  const questionId = useRef<string>("");
  function updateQuestionId() {
    // setQuestionId(`${new Date().getTime()}_${Math.floor(Math.random() * 1000)}`);
    // setQuestionId("test")
    questionId.current = `${new Date().getTime()}_${Math.floor(Math.random() * 1000)}`;
  }
  
  const initMessage = { content: 'What can I do for you?', role: 'assistant' as const, questionId: questionId.current };
  const [messages, setMessages] = useState<Message[]>([initMessage]);

  // 显示过程

  const [sendingMessage, setSendingMessage] = useState(false);

  const handleKeyDown = (event: React.KeyboardEvent<HTMLInputElement>) => {
    if (event.key === "Enter") {
      sendMessage(); // 按下回车，发送消息函数
    }
  };

  // socket
  const { socket_addMessageHandler, socket_removeMessageHandler, socket_sendMessage } = useWebSocket();

  // log click
  const recordClick = (module, is_unfold, level, sub_module="none") => {
    // target: understanding, process, source
    // level: 1 2 3
    scrollToBottom();
    const log_string = `CLICK, ${module}, ${sub_module}, ${level}, ${is_unfold}`
    console.log(log_string);
    socket_sendMessage('log', { content: log_string });
  }

  const recordRating = (ratings, message, is_finished=false) => {
    scrollToBottom();
    if (is_finished) {
      setMessages((prevMessages) =>
        prevMessages.map((msg) =>
          msg.questionId && msg.questionId === message.questionId ? { ...msg, is_finished: true } : msg
        )
      );
    } else {
      setMessages((prevMessages) =>
        prevMessages.map((msg) =>
          msg.questionId && msg.questionId === message.questionId ? { ...msg, is_rated: true } : msg
        )
      );
    }
    
    socket_sendMessage('log', { content: ratings });
  }

  // 处理用户发消息
  const sendMessage = () => {
    if (userInput.trim() !== "") {
      updateQuestionId();
      const newQuery = { content: userInput, role: 'user' as const, questionId: questionId.current/* , timestamp: new Date().toISOString() */ };
      setUserInput("");
      setSendingMessage(true); // 发送消息时禁用发送按钮
      setMessages(messages => [...messages, newQuery]);

      
      startQA(questionId.current); // 开始计时

      // socket - 发送消息
      socket_sendMessage('chat_bot_query', { message: userInput, database_name: getConfig().database_name, display_settings: null /*getDisplaySettings()*/, questionId: questionId.current });
      reset_collapsedState();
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

  const updateChatHistory = () => {
    axios.get(baseURL + '/getChatHistory', {
      params: { database_name: getConfig().database_name }
    })
      .then((response) => {
        if (response.status === 200) {
          const history = response.data['payload'];
          console.log('聊天历史:', history);
          // 用 initMessage
          if (history.length > 0) {
            setMessages([initMessage, ...history]);
          }
          

        } else {
          console.error('获取聊天历史失败:', response.data['message']);
        }
      })
  }

  // 计时工具
  const [startTime, setStartTime] = useState(null);
  const [endTime, setEndTime] = useState(null);

  const handleClearChatHistory = async () => {
    const database_name = getConfig().database_name;
    const response = await axios.postForm(baseURL + '/clearChatHistory', { database_name });
    if (response.status == 200) {
      setMessages([initMessage]);
      // updateChatHistory()
      alert('聊天历史已清空！');
      // forceRefresh(); // 强制刷新界面
    }
  }

  const handleAdopt = (isAdopt, message) => {
    if (startTime) {
      const newEndTime = new Date();
      setEndTime(newEndTime);
      console.log('计时结束:', newEndTime.toLocaleString());
      const duration = (newEndTime - startTime) / 1000;
      console.log('任务持续时间:', duration, '秒');

      scrollToBottom();
      socket_sendMessage('log', { content: `DECISION, ${isAdopt}, ${duration} s` });
      console.log(message)
      setMessages((prevMessages) =>
        prevMessages.map((msg) =>
          msg.questionId && msg.questionId === message.questionId ? { ...msg, is_adopted: true } : msg
        )
      );
    }
  };

  const saveNewMessages = async (messages) => {
    const database_name = getConfig().database_name;
    console.log("messages=", messages)
    axios.post(`${baseURL}/addChatRecords`, { records: messages, database_name: database_name }, { headers: { 'Content-Type': 'application/json' } })
      .then((response) => {
        if (response.data['status'] === 200) console.log("new messages saved");
      })
  }

  // 过程可视化
  const [processTitleVariant, setProcessTitleVariant] = useState("Variant1");
  const [processTitleShow, setProcessTitleShow] = useState("none");
  const [processTitleResult, setProcessTitleResult] = useState(null);
  const [pstage, setPstage] = useState(null);

  // socket - 收消息
  useEffect(() => {

    const handleMessage = message => {
      console.log("Received message:", message);
      const progressData = message.message;
      const newMessages = [];

      if (progressData.progress === 100) {
        console.log("100!")
        setProcessTitleShow("none");


        const srcItems = progressData.message.src.map(src => ({
          src_file_name: src.src_file_name,
          src_page: src.src_page,
          src_row: src.src_row,
          src_col: src.src_col
        }));
        
        const newAnswer = { 
          content: JSON.stringify(progressData.message.ans).replace(/"/g, ""), 
          role: 'assistant', 
          context: progressData.message.context, 
          questionId: questionId.current, 
          src: srcItems,
          is_adopted: false,
          is_rated: true,
          is_finished: true,
          // message_id: `${new Date().getTime()}_${Math.floor(Math.random() * 1000)}`
        } ;
        const newFeedback = { content: null, role: 'feedback' as const, questionId: questionId.current };
        socket_sendMessage('log', { content: `ANSWER DISPLAY, ${JSON.stringify(getDisplaySettings())}` });

        const newStartTime = new Date();
        setStartTime(newStartTime);
        setEndTime(null);

        setMessages(messages => [...messages, newAnswer, newFeedback]);
        // setMessages(messages => [...messages, newAnswer]);
        saveNewMessages([newAnswer]);
        setSendingMessage(false);

      } else if (progressData.progress <= 100) {
        console.log("<100!");
        console.log("progressData.progress=", progressData.progress);
        console.log("progressData=", progressData);

        setProcessTitleVariant("Variant2");
        setProcessTitleShow("block");
        setProcessTitleResult(progressData.result);
        setPstage(progressData.message);

        // AI 理解可视化
        // console.log(progressData.understanding);
        if (progressData.understanding) {
          const understandingMessage = {
            content: null,
            role: "process",
            questionId: questionId.current,
            progress: progressData.progress,
            understanding: progressData.understanding,
          };
          newMessages.push(understandingMessage);
          // setMessages((messages) => [...messages, understandingMessage]);
        }

        // 历史过程可视化
        const progressMessage = {
          content: "Processing...",
          role: "process",
          questionId: questionId.current,
          progress: progressData.progress,
          stage_cn: progressData.message[0],
          stage_en: progressData.message[1],
          variant: "Variant0", // 目前定义为psht无序列表点
          result_summary: progressData.result_summary,
          result: progressData.result,
        };
        newMessages.push(progressMessage);
        // setMessages((messages) => [...messages, progressMessage]);

      }
      else {
        console.log("else!")
        const newAnswer = { content: JSON.stringify(progressData), role: 'process', questionId };
        newMessages.push(newAnswer);
        // setMessages(messages => [...messages, newAnswer]);
      }

      if (newMessages.length > 0) {
        saveNewMessages(newMessages);
        setMessages(messages => [...messages, ...newMessages]);
      };
      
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
      const response = await axios.postForm(baseURL + '/uploadFile', { file: file, database_name: getConfig().database_name });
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
    const database_to_clear = getConfig().database_name;
    const response = await axios.postForm(baseURL + '/clearDatabase', { database_name: database_to_clear });
    if (response.status == 200) {
      // fetchDB(); // 更新可能尚未同步
      // 直接从Dbs中删除
      dbs.splice(dbs.indexOf(database_to_clear), 1);

      // 把当前数据库设为列表中的第一个数据库
      setCurDb(dbs.length > 0 ? dbs[0] : getConfig().default_database_name);
      updateFileList();
      updateChatHistory()
      alert('数据库已清空！');
      forceRefresh(); // 强制刷新界面
    }
  }


  const [invoices, setInvoices] = useState([
    {
      invoice: "LS",
    },
    {
      invoice: "YKY",
    }
  ]);

  const updateFileList = () => {
    axios.postForm(baseURL + '/getFileList', { database_name: getConfig().database_name })
      .then((response) => {
        if (response.status === 200) {
          const file_list = response.data['payload']['list'];
          console.log('获取文件列表成功:', file_list.map(str => ({ invoice: str })));

          setInvoices([
            // ...file_list.map(str => ({ invoice: str }))
            ...file_list.sort().map(str => ({ invoice: str })) // 按字母顺序排序
          ]);

          console.log(invoices)
        } else {
          console.error('获取文件列表失败:', response.data['message']);
        }
      })
      .finally(() => {
      });
  }//更新一下强制刷新一下界面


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





  const panelGroupStyle = {
    width: windowWidth - 250, // For example, subtract 250px for a sidebar or other UI elements
    height: windowHeight // Subtract 100px assuming there's some top bar or padding
  };


  // 换页
  const [showDB, setShowDB] = useState(false);

  const handleNavigateToDB = () => {
    setShowDB(true);
    setShowReview(false);
    setSrcInfo(null); // 退出界面时清空srcInfo
    console.log("show db!")
  }

  const handleSourceClick = (srcItem: SrcInfo) => {
    const filename = srcItem.src_file_name;
    recordClick("source", true, 2)
    setFilename(filename);
    setSrcInfo(srcItem);
    setShowReview(true);

  }

  const handleNavigateToHome = () => {
    setShowDB(false);
    setShowReview(false);
    setSrcInfo(null);
    console.log("show !")
  }

  // 文件上传组件
  const [isExpanded, setIsExpanded] = useState(true);

  const toggleExpand = () => {
    setIsExpanded(!isExpanded);
  };
  //文件选择
  const handleUploadClick = () => {
    document.getElementById('choose_file').click();
  };

  const chatAreaRef = useRef(null);

  const scrollToBottom = () => {
      requestAnimationFrame(() => {
        if (chatAreaRef.current) {
        chatAreaRef.current.scrollTop = chatAreaRef.current.scrollHeight;
        }
      });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages]);




  return (
    <main className="flex justify-between" style={{ backgroundColor: "", margin: 0, padding: 0 }}>
      <div className="">
        <div className="flex justify-between items-center" style={{}}>
          <div className="flex px-4 py-4 items-center gap-2">
            <div >
              <img src={icon} className="h-3"></img>
            </div>
            <h4 className="font-semibold tracking-tight ">Trust RAG</h4></div>
          <Tabs defaultValue="cn" className="mr-2" onValueChange={handleLanguageChange} style={{ padding: '2px', margin: 0 }}>
            <TabsList className="mr-2" style={{ padding: '4px', height: '70%' }}>
              <TabsTrigger className="text-xs" value="cn" style={{ margin: 0, padding: '4px' }}>CN</TabsTrigger>
              <Separator orientation="vertical" />
              <TabsTrigger className="text-xs" value="en" style={{ margin: 0, padding: '4px' }}>EN</TabsTrigger>
            </TabsList>
          </Tabs>
        </div>
        <Separator />


        <Card className="m-2" style={{ float: 'left', width: '210px', border: '0px', borderLeft: '0px', borderRadius: '0', boxShadow: '0 0 0 0', position: 'relative', top: '20px', backgroundColor: 'rgba(255,255,255,0)' }} >
          <div className='container p-6 '>
            <NavigationMenu orientation='vertical' className='p-2 h-5 py-6' style={{ width: '100%' }}>
              <NavigationMenuList className='flex-col gap-2 p-0 m-0 space-x-0' >

                <NavigationMenuItem >
                  <NavigationMenuTrigger className="gap-2 justify-start text-slate-50 bg-slate-900" style={{ width: '200px', backgroundColor: '#0f172a', color: '#ffffff' }} onClick={handleNavigateToHome}>
                    <HomeIcon className="w-4 h-4" />
                    {language === 'en' ? 'Home' : ' 主页'}</NavigationMenuTrigger>
                </NavigationMenuItem>
                <NavigationMenuItem>
                  <NavigationMenuTrigger className="gap-2 justify-start m-0" style={{ width: '200px' }} onClick={handleNavigateToDB}>
                    <TokensIcon className="w-4 h-4" />
                    {language === 'en' ? 'Database' : '数据库'}</NavigationMenuTrigger>
                </NavigationMenuItem>

                <AlertDialog>
                  <AlertDialogTrigger asChild>
                    <NavigationMenuItem >
                      <NavigationMenuTrigger className="gap-2 justify-start" style={{ width: '200px' }}>
                        <GearIcon className="w-4 h-4" />
                        {language === 'en' ? 'Settings' : ' 设置'}</NavigationMenuTrigger>
                    </NavigationMenuItem>
                  </AlertDialogTrigger>
                  <AlertDialogContent>
                    <AlertDialogHeader>
                      <AlertDialogTitle>显示模式设置</AlertDialogTitle>
                      <Separator />
                      <AlertDialogDescription>
                        <div className="my-10">


                          {Object.entries(settingsConfig).map(([key, { label, options }]) => (
                            <div key={key} className="m-2">
                              <label>{label}:</label>
                              <RadioGroup
                                orientation="vertical"
                                defaultValue={getDisplayMode(key as keyof DisplayOptions)? getDisplayMode(key as keyof DisplayOptions).toString():"0"}
                                onValueChange={(value) => {
                                  console.log(parseInt(value))
                                  console.log(key)
                                  setDisplayMode(key as keyof DisplayOptions, parseInt(value) as DisplayOptions[keyof DisplayOptions]);
                                  logDisplaySettings();
                                }}
                              >
                                {options.map(option => (
                                  <div key={option.value.toString()} className="flex items-center space-x-2 mx-4">
                                    <RadioGroupItem value={option.value.toString()} id={`${key}-${option}`} />
                                    <Label htmlFor={`${key}-${option}`}>{option.label}</Label>
                                  </div>
                                ))}
                              </RadioGroup>
                            </div>
                          ))}
                          {/* {Object.entries(settingsConfig).map(([key, { label, options }]) => (
                            <div key={key} className="m-2">
                              <label>{label}:</label>
                              <RadioGroup
                                orientation="vertical"
                                defaultValue={getDisplayMode(key as keyof DisplayOptions)}
                                onValueChange={(value) => {
                                  setDisplayMode(key as keyof DisplayOptions, value as DisplayOptions[keyof DisplayOptions]);
                                  logDisplaySettings();
                                }}
                              >
                                {options.map(option => (
                                  <div key={option.value} className="flex items-center space-x-2 mx-4">
                                    <RadioGroupItem value={option.value} id={`${key}-${option}`} />
                                    <Label htmlFor={`${key}-${option}`}>{option.label}</Label>
                                  </div>
                                ))}
                              </RadioGroup>
                            </div>
                          ))} */}
                        </div>
                      </AlertDialogDescription>
                    </AlertDialogHeader>
                    <AlertDialogFooter>
                      <AlertDialogAction>确定</AlertDialogAction>
                    </AlertDialogFooter>
                  </AlertDialogContent>
                </AlertDialog>
              </NavigationMenuList>
            </NavigationMenu>
          </div>


          {/* <div className="my-10">
            <b>显示模式设置</b>
            {Object.entries(settingsConfig).map(([key, { label, options }]) => (
              <div key={key} className="m-2">
                <label>{label}:</label>
                <RadioGroup
                  orientation="vertical"
                  defaultValue={getDisplayMode(key as keyof DisplayOptions)}
                  onValueChange={(value) => {
                    setDisplayMode(key as keyof DisplayOptions, value as DisplayOptions[keyof DisplayOptions]);
                    logDisplaySettings();
                  }}
                >
                  {options.map(option => (
                    <div key={option.value} className="flex items-center space-x-2 mx-4">
                      <RadioGroupItem value={option.value} id={`${key}-${option}`} />
                      <Label htmlFor={`${key}-${option}`}>{option.label}</Label>
                    </div>
                  ))}
                </RadioGroup>
              </div>
            ))}
          </div> */}


        </Card>
        <div>
          <Card
            className="container justify-between items-center flex-box"
            style={{ position: "fixed", bottom: 0, left: 0, borderRadius: "4px" }}
          >
            <Card
              className="container py-2 px-2 m-4 gap-2 items-center flex"
              style={{
                position: "fixed",
                bottom: 0,
                left: 0,

  
                width: "194px",
              }}
            >

              {/* 用户切换（数据库切换） */}
              <Avatar>
                <AvatarImage src="" />
                <AvatarFallback>CN</AvatarFallback>
              </Avatar>
              <select
                className="justify-between items-center flex-box"
                onChange={handleDbChange}
                value={dbIndex}
                style={{
                  float: "left",
                  fontSize: "14px",
                  height: "30px",
                  padding: "0 0px",
                  cursor: "pointer",
                  width: "80%",
                }}
              >
                {dbs.map((database) => (
                  <option key={database} value={database}>
                    {database}
                  </option>
                ))}
              </select>
            </Card>
          </Card>
        </div>

      </div>
      <Separator orientation="vertical" style={{ height: windowHeight }} />



      {!showReview ? (

        <div className="Dashboard" style={{ height: windowHeight, position: 'relative', top: 0, margin: 0, padding: 0 }}>

          {!showDB ? (


            <div className="justify-between items-center" style={{ width: windowWidth - 210, height: windowHeight, margin: 0, padding: 0, float: 'left', }}>

              <div className="" style={{}}>
                <div className="justify-between items-center">
                  {/* header */}
                  <div className="flex justify-between items-center px-4 py-4 text-slate-700 sticky top-0 z-50 w-full border-b border-border/40 bg-background/95 backdrop-blur supports-[backdrop-filter]:bg-background/30" style={{position:'fixed',width:windowWidth - 210 }}>
                    <h4 className="scroll-m-20 text-base font-semibold tracking-tight px-4 text-s">{language === 'en' ? 'My Copilot' : '我的文件助手'}</h4>
                    {/* 原数据库选择UI */}

                    {/* <div className="flex round-md justify-between items-center " style={{ backgroundColor: "#e3e8ef", borderRadius: '10px', paddingLeft: '10px', paddingRight: '10px', marginRight: '10px' }}>

                      <TokensIcon onClick={handleNavigateToDB} className="h-4 w-4" style={{ margin: 0, padding: 0, cursor: 'pointer' }} />
                      <p style={{ fontSize: '14px', paddingLeft: '10px' }}>{language === "en" ? "current database:" : "当前数据库:"}</p>
                      <select onChange={handleDbChange} value={dbIndex} style={{ fontSize: '14px', height: '30px', padding: '0 0px', borderColor: '#CBD5E1', borderWidth: '0px', borderRadius: '4px', backgroundColor: "rgba(255,255,255,0)", cursor: "pointer" }}>
                        {dbs.map((database) => (
                          <option key={database} value={database}>{database}</option>
                        ))}
                      </select>
                    </div> */}

                    <div>
          {/* <Button className="m-0" variant='default' onClick={handleClearChatHistory} style={{backgroundColor:'#5bb55d',border:'0px solid #5bb55d',height:'28px',margin:'-20px',marginRight:"2px" }}>新任务</Button> */}

                    <DropdownMenu>
                      <DropdownMenuTrigger>
                        <DotsHorizontalIcon className="mx-4 h-4 w-4" style={{ cursor: 'pointer' }} />
                      </DropdownMenuTrigger>
                      <DropdownMenuContent className="mx-2">
                        <DropdownMenuLabel>{language === "en" ? 'Actions' : '操作'}</DropdownMenuLabel>
                        <DropdownMenuSeparator />
                        <DropdownMenuItem onClick={handleClearChatHistory} style={{ color: 'red' }}>

                          <TrashIcon style={{ color: 'red' }} />
                          {language === "en" ? 'Delete Chat History' : '清空聊天记录'}</DropdownMenuItem>
                      </DropdownMenuContent>
                    </DropdownMenu>
                    </div>
                    
                  
                  </div>
            
                  <ScrollArea
                    key={refreshFlag}
                    className="rounded-md px-4 items-center justify-center mt-4"
                    style={{ maxHeight: windowHeight*0.86, width: windowWidth - 220, overflowY: 'auto' }}
                    ref={chatAreaRef}
                  >
                    <div className="w-2 h-10"></div>
                    <div className="chat-area"  style={{ width:'100%',overflowY: 'auto',display:'flex',flexDirection:'column' }}>
                    {messages.map((message, index) => (
                      message.progress < 100 ? (
                        message.understanding ?
                        <div className="mt-2 mb-2 gap-2" style={{float:'left',width:windowWidth-210}}>
                          <CollapsibleCard
                            key={index}
                            title={language === 'en' ? "Task Understanding" : "任务理解"} 
                            handleCollapsed={recordClick}
                            onToggle={(isCollapsed) => { if (!isCollapsed) incrementClick("understanding") }} // 只有用户展开时才记录点击
                            isCollapsed={collapsedState.understanding === 0}
                            toggleCollapse={() => toggleCollapse('taskUnderstanding')}
                            defaultCollapsed={getDisplayMode("understanding") !== 0} 
                          >
                            <div className='flex gap-4 mt-2 mb-2' style={{ alignItems: "center" }}>
                            <QuestionMarkCircledIcon className="w-4 h-4" style={{  }} />
                            <Card><p className="text-sm text-muted-foreground m-2">{message.understanding}</p>
                              </Card>
                          </div>
                          </CollapsibleCard>
                          </div>
                          :
                          <div className="" style={{float:'left',width:windowWidth-210}}>
                          <CollapsibleCard
                            key={index}
                            title={language === 'en' ? message.stage_en : message.stage_cn} 
                            isCollapsed={collapsedState.process === 0}
                            handleCollapsed={recordClick} 

                            defaultCollapsed={getDisplayMode("process") === 0} 
                            onToggle={(isCollapsed) => { if (!isCollapsed) incrementClick("process") }} 
                            toggleCollapse={() => toggleCollapse('historicalRecords')}
                          >
                            <ProcessTitle
                              process_title={language === 'en' ? message.stage_en : message.stage_cn}
                              stage={message.result_summary}
                              variant={message.variant}
                              show={"block"}
                              isShowMore={collapsedState.process == 2}
                              result={<DisplayList contents={message.result}/>} // list
                              handleCollapsed={recordClick}
                            />
                          </CollapsibleCard>
                          </div>
                      ) : (
                        message.role === 'feedback' ? 
                        // !message.is_adopted && <RatingComponent message={message} record_rating={recordRating} is_before={false}/> :
                        <p></p>
                        :
                        <UserMessage
                          key={index}
                          message={message}
                          handleSourceClick={handleSourceClick}
                          handleRecord={recordClick}
                        /> 
                         
                        
                        
                        
                      )
                    ))}
                    
                      <ProcessTitle
                        process_title="unknown"
                        stage={
                          getDisplayMode("process") !== 0 ? 
                          pstage : 
                          (language === 'en' ? "Processing and searching hard..." : "小助手为您全力查询中")
                        }
                        variant={processTitleVariant}
                        show={processTitleShow}
                        handleCollapsed={recordClick}
                        result={null}
                        isShowMore={true}
                      />
                    
                    </div>
                  </ScrollArea>

                  <div className="send-area flex gap-2 " style={{ position: 'fixed', bottom: 0, right: 0, width: windowWidth - 228, padding: '10px' ,backgroundColor:'#ffffff'}}>
                    <Button variant="ghost" size="icon" disabled={sendingMessage} onClick={() => sendMessage()}>
                      <Link2Icon className="h-4 w-4" />
                    </Button>
                    <Input style={{}} value={userInput} disabled={sendingMessage} onChange={handleInputChange} onKeyDown={handleKeyDown} placeholder="在此输入消息"></Input>
                    <Button variant="default" size="icon" className="" style={{ width: '50px' }} disabled={sendingMessage} onClick={() => sendMessage()}>
                      <PaperPlaneIcon className="h-4 w-4" />

                    </Button>


                  </div>
                </div>
              </div>

            </div>




          ) : (






            <div className="justify-between items-center " style={{ width: windowWidth - 220, height: windowHeight }}>
              {/* 数据库 */}
              <div className="" >
                <div className="flex justify-between items-center px-4" style={{ backgroundColor: '#ffffff' }}>

                  <h4 className="scroll-m-20 text-base font-normal tracking-tight px-4 py-4">{language === 'en' ? 'Current DB' : '当前数据库'}</h4>


                </div><Separator />
                <div className=" items-center justify-center p-4">


                  <div className="space-y-2">
                    <div className="flex gap-3">

                      <select onChange={handleDbChange} value={dbIndex} style={{ width: '50%', height: '40px', padding: '0 10px', borderColor: '#CBD5E1', borderWidth: '1px', borderRadius: '4px' }}>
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
                  {/* <h4 className="text-xl font-semibold py-4">
                    {language === 'en' ? 'Files List' : '文件列表'}
                  </h4> */}
                  <div className="space-y-2 mt-2">
                    <div className="flex gap-3">
                    </div>
                    <Button variant="outline" style={{ boxShadow: '0 2px 4px rgba(0,0,0,0.1)', borderRadius: '18px' }}
                      onClick={handleUploadClick}
                    >
                      <PlusIcon className="h-4 w-4" />
                      {language === 'en' ? "Choose Files" : "选择新文件"}
                    </Button>
                    <Input type="file" id="choose_file" multiple onChange={handleFileChange} style={{ marginBottom: '10px', cursor: 'pointer', display: 'none' }} />

                  </div>
                  <ScrollArea style={{ height: windowHeight * 0.3 }} className="space-y-2">
                    <div className="space-y-2">
                      {invoices.map((invoice) => (
                        <TaskBox
                          key={invoice.invoice}
                          invoice={invoice}
                          onItemClick={handleTableCellClick}
                        />
                      ))}

                      {files.length > 0 ? (
                        <Card

                          style={{
                            position: 'fixed',
                            right: '10px',
                            bottom: '70px',
                            width: '300px',
                            backgroundColor: '',
                            color: '',
                            transition: '2s ease-in-out'
                          }}
                        >
                          <CardHeader className="text-slate-900 py-2 font-medium" style={{ alignItems: 'center' }}>
                            <div style={{ display: 'flex', justifyItems: 'between', width: "100%" }}>
                              <h2 style={{ flex: 1 }}>File Upload</h2>
                              <button onClick={toggleExpand} style={{ border: 'none', padding: '', cursor: 'pointer' }}>
                                {isExpanded ? <ChevronDownIcon className="w-4 h-4" /> : <ChevronUpIcon className="w-4 h-4" />}
                              </button>
                            </div>
                          </CardHeader>
                          <Separator />
                          {/* {isExpanded && ( */}
                          <div className={`transition-height duration-100 ease-in-out ${isExpanded ? 'max-h-screen' : 'max-h-0'}`} style={{ overflow: 'hidden' }}>

                            <div>
                              <div className="m-2">
                                <ScrollArea className="max-h-32" style={{ width: '100%', overflowY: 'scroll' }}>
                                  {files.map((file, index) => (
                                    <Daishangchuan key={index} index={index} filename={file.name} filesize={file.size} />
                                  ))}
                                </ScrollArea>
                              </div>
                              <div className="m-2">
                                {progress.map((msg, index) => {
                                  //尝试解析
                                  let progressData;
                                  try {
                                    progressData = JSON.parse(msg);
                                  } catch (error) {
                                    console.error('无法解析消息字符串为 JSON 对象:', error);
                                    return null;
                                  }

                                  //从json获取progress值
                                  const progressValue = progressData.progress;
                                  const progressInfo = progressData.message;

                                  //渲染ui
                                  if (progressValue < 100) {
                                    return (
                                      <div key={index} className="m-2">
                                        <CardDescription className="text-slate-900">{progressInfo}</CardDescription>
                                        <Progress value={progressValue} style={{ height: '10px', marginTop: '6px' }} />
                                      </div>
                                    );
                                  } else if (progressValue >= 100) {
                                    return (
                                      <div key={index} className="m-2 gap-2" style={{ display: 'flex', justifyItems: 'right', marginLeft: 'auto' }}>
                                        <CardDescription className="text-slate-900">上传完成</CardDescription>
                                        <img src={ful} className="w-4 h-4" />
                                      </div>
                                    )
                                  } else {
                                    return <div></div>
                                  }
                                })}
                                <div className="flex" variant="outline" style={{ width: '100%', right: '0' }}>
                                  <Button onClick={handleUpload}>上传已选文件</Button>
                                </div>

                              </div>
                            </div>
                          </div>


                        </Card>
                      ) : (
                        <div className="py-2 space-y-2"></div>
                      )}

                      {/* {progress.map((msg, index) => {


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
                      })} */}

                    </div>
                  </ScrollArea>
                  {/* style={{ position: 'fixed', bottom: 0, right: 0, width: windowWidth - 290, padding: '10px' }} */}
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


                  <div className="button-area space-y-2" style={{ position: 'fixed', bottom: 0, right: 0, width: windowWidth - 230, padding: '10px', borderTop: '1px solid #e2e8f0' }}>
                    {/* <Button variant="outline" id="button_cleardb" onClick={handleClearDB} style={{ color: '#dd524c', width: '100%' }}>
                      <TrashIcon /> 清空数据库
                    </Button> */}
                    {/* <Button variant="destructive" id="button_cleardb" onClick={handleClearDB} style={{  width: '100%' }}>
                      <TrashIcon /> 清空数据库
                    </Button> */}
                    {/* <Button id="button_initdb" style={{ width: '100%' }} onClick={handleUpload}>
                      上传已选文件</Button> */}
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
          )
          }

        </div>) : (
        <div style={panelGroupStyle}>
          <Breadcrumb className="p-4">
            <BreadcrumbList>
              <BreadcrumbItem>
                <BreadcrumbLink onClick={() => handleTableCellClick({'invoice':filename})} style={{ cursor: 'pointer' }}> {!showDB ? ("Home") : ("Database")} </BreadcrumbLink>
              </BreadcrumbItem>
              <BreadcrumbSeparator />
              <BreadcrumbItem>
                <BreadcrumbLink href="/">{filename}</BreadcrumbLink>
              </BreadcrumbItem>
            </BreadcrumbList>
          </Breadcrumb>
          <ExcelReader initialFilename={filename} initialSrcInfo={srcInfo} pageHeight={windowHeight * 0.9} pageWidth={windowWidth - 300} />

        </div>
      )}
    </main>
  )
}

export default App
