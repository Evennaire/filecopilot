socket.emit('get_src_files_in_db', {})
socket.on('get_src_files_in_db_answer', (res) => {
    filePathElement.innerText = res.file_list.join('\n');
})

const btn = document.getElementById('btn')
const filePathElement = document.getElementById('filePath')

btn.addEventListener('click', async () => {
    const filePath = await window.electronAPI.openFile()
    filePathElement.innerText = filePath
})

const btn_init = document.getElementById('btn_init')
btn_init.addEventListener('click', async () => {
    
    const filePaths = await window.electronAPI.initDB()
    if (filePaths.length > 0) {
        initDB(filePaths)
    filePathElement.innerText += "\n正在初始化。。。"
    } else {
        alert("请先选择希望加入数据库的文件!")
    }
    
})

const btn_cleardb = document.getElementById('btn_cleardb')
btn_cleardb.addEventListener('click', async () => {
    const res = await window.electronAPI.clearDB()
    if (res == "success") {
        alert("数据库已清空！")
    } else {
        alert("数据库连接失败！")
    }
})

// 发送文件
async function initDB(filePaths) {
    // const fs = require('fs');
    // var data_list = []

    for (const path of filePaths) {
        try {
            // // 同步读取文件内容
            // const content = fs.readFileSync(path);
            // // 将文件内容添加到 data_list 中
            // data_list.push(content);

            // 先用http上传，然后socket发送初始化请求（否则socket长度有限制）
            var res = await window.electronAPI.uploadFile(path);
            console.log(path + " uploaded!");
        } catch (err) {
            console.error("Error reading file:", path, err);
            throw err;
            // 处理读取文件时的错误，例如可以跳过该文件或记录错误
        }
    }

    socket.emit('init_file', { local_paths: filePaths});
}

// todo: 更新初始化进度，现在只是简单显示文字
socket.on('init_file_progress', (progressData) => {
    if (progressData.progress === 100){
        filePathElement.innerText += "\n" + progressData.progress + "% " + progressData.message
        filePathElement.innerText += "\n初始化已完成！"
        alert("初始化已完成！")
    } else {
        filePathElement.innerText += "\n" + progressData.progress + "% " + progressData.message
    }
});