const fs = require('fs');
const axios = require('axios');
var FormData = require('form-data');
const path = require('path')
const { app } = require('electron')

// const server_ip = '183.173.136.145'
// const server_port = '5050'
const server_ip = '127.0.0.1'
const server_port = '5000'

async function sendPostRequest(url, data) {
    // 设置参数
    var formData = new FormData();
    for (var key in data) {
        var value = data[key];
        if (key === "file") {
            formData.append(key, fs.createReadStream(value));
        }
        else {
            formData.append(key, value);
        }
    }
    
    try {
        // 发送请求
        const response = await axios.post(url, formData, {
            headers: {'Content-Type': 'multipart/form-data','Access-Control-Allow-Origin': '*'},
            responseType: 'arraybuffer',
            proxy: false
        })

        // 解析结果
        if (response.headers['content-type'].includes('application/json')) {
            // 返回正常json
            const jsonResponse = JSON.parse(Buffer.from(response.data).toString());
            if (jsonResponse.status == 200) {
                return jsonResponse.payload;
            } else {
                console.error('Post Internal Error: ', jsonResponse.message);
                return null;
            }

        } else {
            // 返回文件
            // 获取原始文件名
            const contentDisposition = response.headers['content-disposition'];
            let filename = 'defaultFilename.ext';  // 默认文件名

            if (contentDisposition) {
                // 首先尝试提取 filename*
                const filenameStarMatch = contentDisposition.match(/filename\*=UTF-8''(.+)/);
                if (filenameStarMatch && filenameStarMatch.length > 1) {
                    filename = decodeURIComponent(filenameStarMatch[1]);
                } else {
                    // 如果 filename* 不存在，则尝试提取 filename
                    const filenameMatch = contentDisposition.match(/filename="?(.+?)"?(?:;|$)/);
                    if (filenameMatch && filenameMatch.length > 1) {
                        filename = filenameMatch[1];
                    }
                }
            }

            // 清理文件名中的非法字符，但允许中文和其他非ASCII字符
            filename = filename.replace(/[\/\\:*?"<>|]/g, '_'); // 替换 Windows 中不允许的字符

            const tempFilePath = path.join(app.getPath('temp'), filename);
            fs.writeFileSync(tempFilePath, Buffer.from(response.data) );
            // 返回文件路径供下载
            return {"tempFilePath" : tempFilePath};
        }

    } catch (error) {
        console.error('Post Web Error: ', error);
        return null;
    }
}

module.exports={
    sendPostRequest, server_ip, server_port
}