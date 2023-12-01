
var selectedFolders = ["D:\\projects\\filecopilot-任务空间"];

document.getElementById("selectFolder").addEventListener("click", function () {
    window.api.selectFolders(function (selectedFolder) {
        selectedFolders.push(selectedFolder);
    });
});


document.getElementById("initializeButton").addEventListener("click", function () {
    window.api.initializeDatabase(selectedFolders, function () {
        // 初始化完成callback
        alert('初始化已完成'); // 弹出提示
    });
})

/*
// 这里可以执行初始化数据库的操作，并将文件夹范围传递给后端
// 例如，使用JavaScript fetch API 发送数据到后端API
fetch("/api/initialize", {
    method: "POST",
    body: JSON.stringify({ folders: folderPaths }),
    headers: {
        "Content-Type": "application/json"
    }
})
.then(response => response.json())
.then(data => {
    // 处理后端的响应，例如显示成功消息或错误消息
    alert("数据库初始化完成！");
})
.catch(error => {
    // 处理错误情况
    console.error("初始化数据库时发生错误: " + error);
});*/

/* 回传数据
document.getElementById("ButtonOK").addEventListener("click", button_ok);
function button_ok() {
    var res = { "cmd": "OK", "data": elements };
    CefSharp.PostMessage(JSON.stringify(res));
}*/