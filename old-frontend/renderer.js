/**
 * This file is loaded via the <script> tag in the index.html file and will
 * be executed in the renderer process for that window. No Node.js APIs are
 * available in this process because `nodeIntegration` is turned off and
 * `contextIsolation` is turned on. Use the contextBridge API in `preload.js`
 * to expose Node.js functionality from the main process.
 */
document.addEventListener('DOMContentLoaded', function () {
    const square1 = document.getElementById('box1');
    const square2 = document.getElementById('newBox');

    square1.addEventListener('click', function () {
        

        // 显示第二个方块
        square2.style.display = 'block';
    });
});