function fileSelected(input) {
    var file = input.files[0];
    if (file) {
        uploadFile(file);
    }
}

function uploadFile(file) {
    // 这里可以添加文件上传的逻辑，比如使用 XMLHttpRequest 或 Fetch API
    // 可以发送文件到服务器，保存或处理文件
    console.log("Uploading file:", file.name);
}

// 可以在 dropHandler 中调用相同的上传逻辑
function dropHandler(event) {
    event.preventDefault();
    var files = event.dataTransfer.files;
    if (files.length > 0) {
        uploadFile(files[0]);
    }
}

// 取消浏览器对拖放事件的默认处理
document.body.addEventListener("dragover", function (event) {
    event.preventDefault();
});
document.body.addEventListener("drop", function (event) {
    event.preventDefault();
});
