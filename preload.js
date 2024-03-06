/**
 * The preload script runs before. It has access to web APIs
 * as well as Electron's renderer process modules and some
 * polyfilled Node.js functions.
 *
 * https://www.electronjs.org/docs/latest/tutorial/sandbox
 */
window.addEventListener('DOMContentLoaded', () => {
    const replaceText = (selector, text) => {
        const element = document.getElementById(selector)
        if (element) element.innerText = text
    }

    for (const type of ['chrome', 'node', 'electron']) {
        replaceText(`${type}-version`, process.versions[type])
    }
})



// 定义前后端接口

const { contextBridge, ipcRenderer } = require('electron')

window.electronAPI = {
    openFile: () => ipcRenderer.invoke('dialog:openFile'),
    initDB: () => ipcRenderer.invoke('init-db'),
    uploadFile: (filepath) => ipcRenderer.invoke('upload-file', filepath),
    fillFile: (filepath) => ipcRenderer.invoke('fill-file', filepath),
    saveFile: (url)=> ipcRenderer.invoke('save-file', url),
    downloadFile: (url)=> ipcRenderer.invoke('download-file', url),
    clearDB: () => ipcRenderer.invoke('clear-db'),
}

// contextBridge.exposeInMainWorld('electronAPI', {
//     openFile: () => ipcRenderer.invoke('dialog:openFile'),
//     initDB: () => ipcRenderer.invoke('init-db'),
//     // chatBot: (query) => ipcRenderer.invoke('dialog:chatBot', query),
//     // onUpdateChat: (callback) => ipcRenderer.on('update-chat', callback),
//     uploadFile: (filepath) => ipcRenderer.invoke('upload-file', filepath),
//     downloadFile: (url)=> ipcRenderer.invoke('download-file', url)
// })