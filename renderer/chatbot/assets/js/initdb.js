const btn = document.getElementById('btn')
const filePathElement = document.getElementById('filePath')

btn.addEventListener('click', async () => {
    const filePath = await window.electronAPI.openFile()
    filePathElement.innerText = filePath
})

const btn_init = document.getElementById('btn_init')
btn_init.addEventListener('click', async () => {
    filePathElement.innerText += "\n正在初始化。。。"
    await window.electronAPI.initDB()
    alert("初始化已完成！")
    filePathElement.innerText += "\n初始化已完成！"
})