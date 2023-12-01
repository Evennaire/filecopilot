const fs = require('fs');
const axios = require('axios');
var FormData = require('form-data');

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
    // 发送请求
    try {
        const response = await axios.post(url, formData, {
            headers: {'Content-Type': 'multipart/form-data','Access-Control-Allow-Origin': '*'},
            proxy: false
        })

        if (response.data.status == 200) {
            return response.data.payload;
        } else {
            console.error('Post Internal Error: ', response.data.message);
            return null;
        }

    } catch (error) {
        console.error('Post Web Error: ', error);
        return null;
    }
}

module.exports={
    sendPostRequest,
}