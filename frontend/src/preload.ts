// See the Electron documentation for details on how to use preload scripts:
// https://www.electronjs.org/docs/latest/tutorial/process-model#preload-scripts
const { contextBridge, ipcRenderer } = require('electron');

/**
 * Exposes IPC functionality to the renderer process.
 * @param {string} channel - The IPC channel to send data to.
 * @param {any} data - The data to send.
 */
contextBridge.exposeInMainWorld('electron', {
    sendData: (channel, data) => {
        const validChannels = ["save-json"];
        if (validChannels.includes(channel)) {
            ipcRenderer.send(channel, data);
        }
    }
});