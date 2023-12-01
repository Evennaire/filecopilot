/**
 * This file is loaded via the <script> tag in the index.html file and will
 * be executed in the renderer process for that window. No Node.js APIs are
 * available in this process because `nodeIntegration` is turned off and
 * `contextIsolation` is turned on. Use the contextBridge API in `preload.js`
 * to expose Node.js functionality from the main process.
 */

var chatContainer = document.getElementById("chat-container");
var userInput = document.getElementById("user-input");

userInput.addEventListener("keyup", async function(event) {
    if (event.key === "Enter") {
        // 用户按下 Enter 键时，将用户输入的消息添加到对话容器中，并清空输入框
        var userMessage = userInput.value;
        addMessage("User", userMessage);
        userInput.value = "";

        await window.electronAPI.chatBot(userMessage)
        
    }
});

window.electronAPI.onUpdateChat((_event, message) => {
    addMessage("Bot", message);
})

function addMessage(sender, message) {
    var messageDiv = document.createElement("div");
    messageDiv.className = "message";
    messageDiv.textContent = sender + ": " + message;
    chatContainer.appendChild(messageDiv);
}



const btn = document.getElementById('btn')
const filePathElement = document.getElementById('filePath')

btn.addEventListener('click', async () => {
  const filePath = await window.electronAPI.openFile()
  filePathElement.innerText = filePath
})

const btn_init = document.getElementById('btn_init')
btn_init.addEventListener('click', async () => {
  window.electronAPI.initDB()
})