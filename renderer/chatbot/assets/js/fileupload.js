// 文件上传部分

const { func } = require("electron-edge-js");

function fileSelected(input) {
    var files = input.files;
    if (files.length > 0) {
        // 显示文件列表
        displayFileList();
        // 上传文件
        [...files].forEach((file)=>uploadFile(file))
        addAskCardMessage(["填表","加入数据库"])
    }
}

async function uploadFile(file) {
    // 发送文件到服务器，并处理文件，返回处理好的文件tmp路径
    // todo: 处理进行中提示
    console.log("Uploading file:", file.path);
    console.log(file.path)
    var res = await window.electronAPI.uploadFile(file.path)
    console.log(file.path+ " uploaded!");
}

async function fillFile(file) {
    // 发送文件到服务器，并处理文件，返回处理好的文件tmp路径
    // todo: 处理进行中提示
    addMessage("Bot", "正在填写文件：" + file.path + " ...");
    console.log("Filling table:", file.path);
    console.log(file.path)

    // http写法
    // var download_info = await window.electronAPI.fillFile(file.path)
    // console.log(file.path+ " filled!");

    // if (download_info != null) {
    //     showDownloadButton(download_info)
    // } else {
    //     // 上传填表失败
    //     alert("Fill table failed!")
    // }

    // socket写法
    console.log("sending fill file" + file.path );
    // socket.emit('test', "test")
    socket.emit('test', file.path);
    console.log("sent!")

}

function showDownloadButton(download_info) {
    var filename = download_info.filename
    var url = download_info.downloadUrl
    addFileMessage(filename, url);
}

function handleCardClick(cardName, index) {
    console.log("Clicked card:", cardName, "at index", index);
    // 根据点击的卡片名称或索引执行不同的操作
    if (index === 0){
        // 填表
        var files = document.getElementById('file-input').files;
        [...files].forEach((file)=>fillFile(file))
    }
}


// UI 部分

function addAskCardMessage(cardList) {
    var cardsHTML = cardList.map((card, index) => 
        `<button class="card-button" onclick="handleCardClick('${card}', ${index})">${card}</button>`
    ).join('');

    var messageHTML = `
    <div class="message">
        <img src="./assets/icons/you_icon.png" alt="Your Icon">
        <div>您想对该文件做什么？</div>
        <div class="card-container">${cardsHTML}</div>
    </div>`;

    chatContainer.innerHTML += messageHTML;
}

function addFileMessage(filename, url) {
    var messageHTML = `
        <div class="message">
            <img src="./assets/icons/bot_icon.png" alt="Bot Icon">
            <div class="message-text">
                这是你要获取的文件。
                <div class="download-box">
                    <span id="download-filename">${filename}</span>
                    <div id="download-icon" class="download-button" onclick="window.electronAPI.saveFile('${url}')">
                        <img src="./assets/icons/download.png" style="width:10px;height:10px;margin:2px;">
                    </div>
                </div>
            </div>
        </div>`;

    chatContainer.innerHTML += messageHTML;
}

// 显示文件列表
function displayFileList() {
    var fileListArea = document.getElementById('filelist-area');
    var fileList = document.getElementById('file-list');

    // 显示文件列表部分
    fileListArea.style.display = 'block';

    // 遍历已上传的文件列表，添加到显示列表中
    var files = document.getElementById('file-input').files;
    for (var i = 0; i < files.length; i++) {
        var file = files[i];

        // 创建列表项
        var listItem = document.createElement('li');
        listItem.textContent = file.name;
        listItem.classList.add('file-item-'+i);
        listItem.classList.add('file-item');

        // 创建包含插号的元素
        var closeButton = document.createElement('img');
        closeButton.src = './assets/icons/close-test.png';
        closeButton.alt = 'Close';
        closeButton.classList.add('close-button');

        var filetype = document.createElement('img');
        filetype.src='./assets/icons/filetype.png';
        filetype.alt = 'type';
        filetype.classList.add('filetype-icon');

        var loadingButton1 = document.createElement('img');
        loadingButton1.src = './assets/icons/loading-one.png';
        loadingButton1.alt = 'loading1';
        loadingButton1.classList.add('loading-button');

        var loadingButton2 = document.createElement('img');
        loadingButton2.src = './assets/icons/loading-one.png';
        loadingButton2.alt = 'loading1';
        loadingButton2.classList.add('loading-button');

        // 添加点击事件，用于切换 loading button
        loadingButton1.addEventListener('click', function () {
            clickCount++;
            toggleLoadingButton(clickCount % 2);
        });

        loadingButton2.addEventListener('click', function () {
            clickCount++;
            toggleLoadingButton(clickCount % 2);
        });

        // 初始时显示 loading button1，隐藏 loading button2
        loadingButton1.style.display = 'block';
        loadingButton2.style.display = 'none';

    

        // 添加点击事件，用于删除文件项并设置蓝色边框
        listItem.addEventListener('click', function () {
            // 删除蓝色边框
            var allFileItems = document.querySelectorAll('.file-item');
            allFileItems.forEach(function (item) {
                item.classList.remove('selected-file');
            });

            // 设置蓝色边框
            this.classList.add('selected-file');

            
        });

        // 添加点击事件，用于删除文件项
        closeButton.addEventListener('click', function() {
            deleteFileItem(listItem);
        });

       // 将元素添加到列表项中
       listItem.appendChild(closeButton);
       listItem.appendChild(filetype);
       listItem.appendChild(loadingButton1);
       listItem.appendChild(loadingButton2);

        // 添加到文件列表
        fileList.appendChild(listItem);
        // 滚动到最下面
    fileListArea.scrollTop = fileListArea.scrollHeight;
    }
    function toggleLoadingButton(isLoadingButton1) {
        if (isLoadingButton1) {
            loadingButton1.style.display = 'block';
            loadingButton2.style.display = 'none';
        } else {
            loadingButton1.style.display = 'none';
            loadingButton2.style.display = 'block';
        }
    }
}

// 删除文件项的函数
function deleteFileItem(item) {
    item.parentNode.removeChild(item);
}

// 可以在 dropHandler 中调用相同的上传逻辑
function dropHandler(event) {
    event.preventDefault();
    var files = event.dataTransfer.files;
    document.getElementById('file-input').files = files
    if (files.length > 0) {
        // 显示文件列表
        displayFileList();
        // 上传文件
        [...files].forEach((file)=>uploadFile(file))
        addAskCardMessage(["填表","加入数据库"])
    }
}

// 取消浏览器对拖放事件的默认处理
document.body.addEventListener("dragover", function (event) {
    event.preventDefault();
});
document.body.addEventListener("drop", function (event) {
    event.preventDefault();
});
