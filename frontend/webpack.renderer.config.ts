import type { Configuration } from 'webpack';
import { TsconfigPathsPlugin } from 'tsconfig-paths-webpack-plugin'
import { rules } from './webpack.rules';
import { plugins } from './webpack.plugins';

rules.push(
  {
  test: /\.css$/,
  use: [
    { loader: 'style-loader' },
    { loader: 'css-loader' },
    {
      loader: "postcss-loader",
      options: {
        postcssOptions: {
          plugins: [require("tailwindcss"), require("autoprefixer")],
        },
      },
    },
  ],
},

);



export const rendererConfig: Configuration = {
  module: {
    rules,
  },
  plugins,
  resolve: {
    extensions: ['.js', '.ts', '.jsx', '.tsx', '.css'],
    plugins: [new TsconfigPathsPlugin()],
    // fallback: {
    //   // 为了引入 exceljs
    //   "async_hooks": false,  // 如果不需要在渲染器进程使用 async_hooks
    //   "stream": false,  // 如果不需要在渲染器进程使用 stream
    //   "fs": false,  // 渲染器进程通常不访问文件系统
    //   "crypto": false,
    //   "os": false,
    //   "constants": false,
    //   "zlib": false,
    //   "core-js/modules/es.promise": false,
    //   "core-js/modules/es.object.assign": false,
    //   "core-js/modules/es.object.keys": false,

    // }
  },
};
