function showPopup() {
    var popup = document.querySelector('.popup-container');
    var overlay = document.querySelector('.overlay');
    popup.style.display = 'block';
    overlay.style.display = 'block';
}

// 弹出框关闭函数
function closePopup() {
    var popup = document.querySelector('.popup-container');
    var overlay = document.querySelector('.overlay');
    popup.style.display = 'none';
    overlay.style.display = 'none';
}

// 在页面加载完成后调用 showPopup 函数
window.onload = function () {
    showPopup();   
}