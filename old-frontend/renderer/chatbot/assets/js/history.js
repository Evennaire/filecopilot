function showSubContent(subTabName) {
    // 先隐藏所有子内容块
    var subContents = document.getElementsByClassName("sub-content");
    for (var i = 0; i < subContents.length; i++) {
        subContents[i].style.display = "none";
    }

    // 显示对应的子内容块
    var subContentToShow = document.getElementById(subTabName + "-content");
    if (subContentToShow) {
        subContentToShow.style.display = "block";
    }
}

function showHistoryByTime(time) {
    // 在这里根据选中的时间加载并显示对应的历史对话内容
    var historyChatDisplay = document.getElementById("history-chat-display");
    // 清空显示区域，加载并显示选中时间的历史对话内容
    historyChatDisplay.innerHTML = "<p>这里显示 " + time + " 的历史对话</p>";
}