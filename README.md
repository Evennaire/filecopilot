# File Copilot

Quick start from https://github.com/electron/electron-quick-start

## Installation & Run

1. 在`python_api`文件夹下安装并本地运行flask后端：

   ```
   pip3 install -r requirements.txt
   flask run
   ```

2. 安装[Node.js（推荐版本14）]()和[npm]()最新版本

3. 根目录下运行Electron

   ```
   npm install // 可加镜像：--registry=http://registry.npmmirror.com
   npm start
   ```

   注意：如果出现iohook报错`Error: Cannot find module ... node_modules/iohook/builds/electron-v87-...`，在[iohook预编译版本](https://github.com/wilix-team/iohook/releases)下载对应文件[iohook-v0.9.3-electron-v87-win32-x64.tar.gz](https://github.com/wilix-team/iohook/releases/download/v0.9.3/iohook-v0.9.3-electron-v87-win32-x64.tar.gz)，解压后按照格式放入node_modules/iohook/builds文件夹里

