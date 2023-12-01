var chatContainer = document.getElementById("chat-container");
var userInput = document.getElementById("user-input");

userInput.addEventListener("keyup", async function(event) {
    if (event.key === "Enter") {
        // 用户按下 Enter 键时，将用户输入的消息添加到对话容器中，并清空输入框
        var userMessage = userInput.value;
        addMessage("You", userMessage);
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