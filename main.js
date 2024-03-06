// Modules to control application life and create native browser window
const { app, BrowserWindow, ipcMain, dialog } = require('electron')
const path = require('path')
const fs = require('fs');
const ioHook = require('iohook')
/*
// 使用绝对路径构建模块路径
const iohookPath = path.join(__dirname, 'node_modules', 'iohook', 'build', 'Release', 'iohook.node')
// 引入 ioHook 模块
const ioHook = require(iohookPath)  */

const { sendPostRequest } = require("./modules/utils")
const { getElementInfoFromCursor } = require('./modules/uicontroller');
const { getCurrentFilepath } = require('./modules/filecontroller')
const { chatBot, initDB, clearDB, uploadFile, fillFile, downloadFile, } = require('./modules/api');
// const { func } = require('electron-edge-js');
let mainWindow = null;
let chatbotWindow = null;
let filePathsDB = [];

function createWindow () {
    //暂时用不到浮窗的话先关了
    /* mainWindow = new BrowserWindow({
        // width: 800,
        // height: 600,
        frame: false, // 隐藏窗口边框
        resizable: true, // 允许调整窗口大小
        transparent:true,
        webPreferences: {
            preload: path.join(__dirname, 'preload.js')
        }
    })
    mainWindow.loadFile('index.html') */
    // mainWindow.webContents.openDevTools()

    chatbotWindow = new BrowserWindow({
      width: 1000,
      height: 700,
      webPreferences: {
        nodeIntegration: true,
        contextIsolation: false,
        preload: path.join(__dirname, 'preload.js')
      }
    });
    chatbotWindow.loadFile('./renderer/chatbot/chatbot.html');
    // chatbotWindow.webContents.openDevTools()

    // 注册iohook事件
    ioHook.on('mouseclick', on_win_events); // mouseclick, mousedown, mousemove, mouseup, mousedrag, mousewheel, mouse, keyup, keydown
    ioHook.on('keyup', on_win_events);
    ioHook.start(false); // pass true to start in DEBUG mode.
}

// This method will be called when Electron has finished
// initialization and is ready to create browser windows.
// Some APIs can only be used after this event occurs.
app.whenReady().then(() => {
    // 主进程处理来自页面的消息
    ipcMain.handle('dialog:openFile', handleFileOpen)
    ipcMain.handle('init-db', hanleInitDB)
    ipcMain.handle('clear-db', handleClearDB)
    ipcMain.handle('upload-file', handleUploadFile)
    ipcMain.handle('fill-file', handleFillFile)
    ipcMain.handle('download-file', handleDownloadFile)
    ipcMain.handle('save-file', handleSaveFile)

    createWindow()
    app.on('activate', function () {
        // On macOS it's common to re-create a window in the app when the
        // dock icon is clicked and there are no other windows open.
        if (BrowserWindow.getAllWindows().length === 0) createWindow()
    })
})

// Quit when all windows are closed, except on macOS. There, it's common
// for applications and their menu bar to stay active until the user quits
// explicitly with Cmd + Q.
app.on('window-all-closed', function () {
    ioHook.unload();
    ioHook.stop();
    if (process.platform !== 'darwin') app.quit()
})






// In this file you can include the rest of your app's specific main process
// code. You can also put them in separate files and require them here.

function on_win_events(event) {
    //console.log(event);
    if (event.type == "mouseclick") {
        // 鼠标事件
        // 获取鼠标点击元素
        getElementInfoFromCursor({ x: event.x, y: event.y }, function(error, result) {
            if (error) throw error;
            //console.log(JSON.parse(result).autoids[0].control_type);
            // 如果是单元格类型DataItem
            if (JSON.parse(result).autoids[0].control_type === "DataItem") {
                console.log("点击单元格：" + JSON.parse(result).autoids[0].autoid + " 文本：" + JSON.parse(result).text)
                
                // 获取当前打开文件（xlsx，word）
                getCurrentFilepath({}, async function(error, filepath) {
                    if (error) throw error;
                    if (filepath) { // 文件名不为空，肯定为xlsx或word
                        console.log(filepath)
                        
                        const structuredContent = await sendPostRequest('http://127.0.0.1:5000/processFile', { "file" : filepath });
            
                        if (structuredContent) {
                            console.log("解析后的文件：" + JSON.stringify(structuredContent));
                        } else {
                            // 读取失败的处理
                            console.error('Failed to process file:', filepath);
                        }

                        // chatbotWindow = new BrowserWindow({
                        //     width: 200,
                        //     height: 400,
                        //     webPreferences: {
                        //         nodeIntegration: true,
                        //         preload: path.join(__dirname, 'preload.js')
                        //     }
                        // });
                        // chatbotWindow.setPosition(event.x, event.y);
                        // chatbotWindow.setAlwaysOnTop(true, 'normal');
                        // chatbotWindow.loadFile('./renderer/chatbot/chatbot.html');
                        // // typelineWindow.webContents.openDevTools()
                    }
                });


            }
            
        })
    } else if (event.type == "keyup") {
        // 键盘事件
    }
}


async function handleFileOpen () {
    const { canceled, filePaths } = await dialog.showOpenDialog({
        properties: ['openFile', 'multiSelections']
    })
    if (!canceled && filePaths.length > 0) {
        filePathsDB = filePaths;
        return filePaths.join('\n');
    }
}

// 文件初始化接口
function hanleInitDB() {
    return filePathsDB
}

async function handleClearDB() {
    var res = await clearDB()
    return "success"
}

// 上传单个文件接口
async function handleUploadFile(event, filepath) {
    console.log("backend handle upload file" + filepath)
    var res = await uploadFile(filepath)
    console.log("backend file uploaded" + res)

    return {"success": true}
}

async function handleFillFile(event, filepath) {
    var filled_file_path = await fillFile(filepath)
    if (filled_file_path != null) {
        console.log("backend file filled" + filled_file_path)
    } else {
        console.log("backend file filled failed " + filepath)
    }
    return {"filename": path.basename(filled_file_path), "downloadUrl": filled_file_path}
}

async function handleDownloadFile(event, filepath) {
    var filled_file_path = await downloadFile(filepath)
    if (filled_file_path != null) {
        console.log("backend file filled" + filled_file_path)
    } else {
        console.log("backend file filled failed " + filepath)
    }
    return {"filename": path.basename(filled_file_path), "downloadUrl": filled_file_path}
}

async function handleSaveFile(event, url) {
    console.log("handleSaveFile" + url)

    let win = BrowserWindow.getFocusedWindow();

    // 显示保存文件对话框
    const { filePath } = await dialog.showSaveDialog(win, {
        title: '保存文件',
        defaultPath: path.basename(url), // 提供默认的文件名
        // 这里可以设置 filters 属性来限制文件类型
    });

    if (filePath) {
        try {
            // 将文件移动到用户选择的位置
            fs.renameSync(url, filePath);
        } catch (error) {
            console.error('文件移动失败:', error);
        }
    } else {
        console.log('文件保存已取消');
    }
}