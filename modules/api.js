const { sendPostRequest } = require("./utils")
var path = require('path');


function scanFile() {
}

function isFileToProcess(filepath) {
    if (filepath.endsWith(".xlsx") || filepath.endsWith(".docx") || filepath.endsWith(".xls") || filepath.endsWith(".pdf")) {
        return true;
    }
    return false;
}

//input: list of string (filenames)
//ret: none
async function initDB(filePathsDB) {
    for (var i = 0; i < filePathsDB.length; i++) {
        var filepath = filePathsDB[i]
        // 读取文件
        if (isFileToProcess(filepath)) {
            const structuredContent = await sendPostRequest('http://127.0.0.1:5000/processFile', { 
                "file" : filepath, 
                "filepath": filepath 
            });
            
            if (structuredContent) {
                console.log("解析后的文件：" + JSON.stringify(structuredContent));
                const jsonList = JSON.stringify(structuredContent);
                const fileName = path.basename(filepath);


                await sendPostRequest('http://127.0.0.1:5000/createEmbedding', {
                    stringList: jsonList,
                    name: fileName,
                });
                console.error('Successfully processed file:', filepath);
            } else {
                // 读取失败的处理
                console.error('Failed to process file:', filepath);
            }
        }
    }
}


// input: user query
// ret: string
async function chatBot(query) {
    console.log("User query: " + query)
    const res = await sendPostRequest("http://127.0.0.1:5000/queryAgent", { "string" : query })
    console.log("Query Ans: " + res)
    return res.answer
}

// input: file path to upload
// ret: string
async function uploadFile(filepath) {
    console.log("uploading file: " + filepath)
    const res = await sendPostRequest("http://127.0.0.1:5000/uploadFile", { "file" : filepath })
    console.log("file uploaeded " + res.status)
    return res
}

// file name to fill
// ret: filled table
async function fillFile(filepath) {
    console.log("filling file: " + filepath)
    const res = await sendPostRequest("http://127.0.0.1:5000/fillFile", { "filepath" : filepath })
    if (res != null && res.tempFilePath != null) {
        console.log("file filled " + res.tempFilePath)
        return res.tempFilePath
    } else return null
}


module.exports={
    initDB, scanFile, chatBot, uploadFile, fillFile,
} 