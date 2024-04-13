const path = require('path');
const HtmlWebpackPlugin = require('html-webpack-plugin');

module.exports = {
  entry: './src/root.tsx', // 确保入口文件正确指向你的主 JavaScript 文件
  output: {
    filename: 'bundle.js',
    path: path.resolve(__dirname, 'dist'),
    clean: true, // 清理 /dist 文件夹
  },
  plugins: [
    new HtmlWebpackPlugin({
      title: 'Web Version',
      template: './public/index.html' // 确保有一个 HTML 模板
    })
  ],
  module: {
    rules: [
      {
        test: /\.jsx?$/,
        exclude: /node_modules/,
        use: ['babel-loader']
      },
      // 其他 loader 规则
    ]
  },
  devServer: {
    static: {
      directory: './dist',
    },
    open: true, // 自动打开浏览器
    hot: true
  }
};