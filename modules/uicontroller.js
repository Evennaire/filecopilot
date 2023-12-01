const edge = require('electron-edge-js');
// const log =require('electron-log');
// 定义方法
var getElementInfoFromCursor = edge.func({
  // assemblyFile为dll路径
  assemblyFile: './lib/win/dotnet/UIAutomationWrapper.dll',
  // Client为命名空间，CallCallService类名
  typeName: 'UIAutomationWrapper.UIController',   
  // Call为方法名
  methodName: 'getElementInfoFromCursor'
});  


module.exports={
    getElementInfoFromCursor,
} 