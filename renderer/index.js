window.onload=()=>{
    var dropDom=document.querySelector("#dropbox");
    var filePathDisplay = document.querySelector("#file-path-display"); // 用于显示文件路径的 DOM 元素

    //阻止默认行为
    dropDom.ondragenter = dropDom.ondragover = dropDom.ondragleave = (e) => {
        e.preventDefault(); // 阻止默认行为
        return false;
    }

    // 阻止文件拖放默认行为
    dropDom.ondrop = (e) => {
        e.preventDefault(); // 阻止默认行为
        console.log(e.dataTransfer.files[0].path); // 处理拖放的文件
        const filePath = e.dataTransfer.files[0].path; // 获取拖放的文件路径

        filePathDisplay.textContent = filePath; // 显示文件路径在界面上
        
    }
}