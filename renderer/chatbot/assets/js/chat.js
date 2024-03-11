const io = require('socket.io-client');
// const socket = io('http://183.173.136.145:5050');
const socket = io('http://127.0.0.1:5000');

var chatContainer = document.getElementById("chat-container");
var userInput = document.getElementById("user-input");
var sendButton = document.getElementById("send-button");


// 通信部分

// 发送query
function send_query(userMessage){
    addMessage("You", userMessage);
    userInput.value = "";
    
    // await window.electronAPI.chatBot(userMessage)
    socket.emit('chat_bot_query', userMessage);
}


// 接收agent回答(进度)
socket.on('chat_bot_answer_progress', (progressData) => {
    if (progressData.progress === 100){
        console.log(progressData)
        addMessage("Bot", progressData.message);
    } else {
        addMessage("Bot", JSON.stringify(progressData));
    }
    
    // promptUserForInput().then(input => {
    //     socket.emit('user_input', input);
    // });
    
});

// 需要用户反馈
socket.on('request_input', () => {
    promptUserForInput().then(input => {
        socket.emit('user_input', input);
    });
});

socket.on('fill_file_progress', async (progressData) => {
    console.log("on fill file progress return " + JSON.stringify(progressData))
    if (progressData.progress === 100){
        // 填写完成，下载文件
        console.log(progressData)
        // addMessage("Bot", progressData.message);
        filled_file_name = progressData.message;
        var download_info = await window.electronAPI.downloadFile(filled_file_name)

        if (download_info != null) {
            showDownloadButton(download_info)
        } else {
            // 上传填表失败
            alert("Fill table failed!")
        }


    } else {
        addMessage("Bot", JSON.stringify(progressData));
    }
    
    // promptUserForInput().then(input => {
    //     socket.emit('user_input', input);
    // });
    
});


// UI 部分

userInput.addEventListener("keyup", async function(event) {
    if (event.key === "Enter") {
        // 用户按下 Enter 键时，将用户输入的消息添加到对话容器中，并清空输入框
        send_query(userInput.value)
    }
});

sendButton.addEventListener("click", async function(event) {
    // 获取输入框的文本
    var userMessage = userInput.value;
    if (userMessage.trim() !== "") {
        send_query(userMessage)
    }
});

// window.electronAPI.onUpdateChat((_event, message) => {
//     addMessage("Bot", message);
// })

function addMessage(sender, message) {
    var messageDiv = document.createElement("div");
    messageDiv.className = "message";


    // messageDiv.textContent = sender + ": " + message;


    var img = document.createElement("img");
    img.src = "./assets/icons/" + sender.toLowerCase() + "_icon.png";
    img.alt = sender + " Icon";
    messageDiv.appendChild(img);

    var text = document.createElement("span");
    text.textContent = message;
    messageDiv.appendChild(text);

    chatContainer.appendChild(messageDiv);

}