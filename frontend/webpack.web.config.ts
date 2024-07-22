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
      template: './src/index.html' // 确保有一个 HTML 模板
    })
  ],
  module: {
    rules: [
      {
        test: /\.(js|jsx|ts|tsx)$/,
        exclude: /node_modules/,
        use: {
          loader: 'babel-loader',
          options: {
              presets: ['@babel/preset-env', '@babel/preset-react', "@babel/preset-typescript"],
              plugins: [
                ["@babel/plugin-proposal-decorators", { "legacy": true }],
                ["@babel/plugin-proposal-class-properties", { "loose": true }],
                ["@babel/plugin-transform-react-jsx", {
                  "runtime": "automatic"  // 这允许你不必显式导入React
                }]
             ] 
            }
        }
      },
      {
        test: /\.(png|svg|jpg|jpeg|gif)$/i,
        type: 'asset/resource',
      },
      {
        test: /\.css$/,
        use: ['style-loader', 'css-loader'],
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
  },
  resolve: {
    alias: {
      '@': path.resolve(__dirname, 'src'), // 确保这条路径正确指向你的源代码目录
    },
    extensions: ['.tsx', '.ts', '.js', '.jsx'] // 确保包含所有可能的扩展名
},
};