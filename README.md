# File Copilot

## Installation

- 安装python3.9, [Node.js **版本14**]()和[npm]()最新版本
- `python_api/`后端依赖安装：

  ```
  pip3 install -r requirements.txt
  ```
- `frontend/`前端依赖安装：

  ```
  npm install // 可加镜像：--registry=http://registry.npmmirror.com
  ```

## Run

1. `python_api`文件夹下运行flask后端

   ```
      gunicorn -c start.py app:app
   ```

2. `frontend`文件夹下运行electron-forge前端

   ```
      npm start
   ```

## Error Logs

后端如果出现报错 `AttributeError: module 'lib' has no attribute 'X509_V_FLAG_CB_ISSUER_CHECK'`则运行：`pip install pyopenssl --upgrade`

前端如果出现iohook报错 `Error: Cannot find module ... node_modules/iohook/builds/electron-v87-...`，解决方法为：
在[iohook预编译版本](https://github.com/wilix-team/iohook/releases)下载对应文件 `iohook-v0.9.3-electron-v87-[win32/darwin]-x64.tar.gz`，解压后按格式重命名并放入node_modules/iohook/builds文件夹里
