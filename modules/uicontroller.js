let getElementInfoFromCursor;

if (process.platform === 'win32') {
    // Windows
    // const edge = require('electron-edge-js');
    // getElementInfoFromCursor = edge.func({
    //     assemblyFile: './lib/win/dotnet/UIAutomationWrapper.dll',
    //     typeName: 'UIAutomationWrapper.UIController',
    //     methodName: 'getElementInfoFromCursor'
    // });
    getElementInfoFromCursor = function (loc, callback) {
        console.log(loc)
        var ret = {'autoids':[{'autoid': 'TitleBar'}]}
        callback(null, JSON.stringify(ret));
    };
} else if (process.platform === 'darwin') {
    // macOS
    getElementInfoFromCursor = function (loc, callback) {
      console.log(loc)
      var ret = {'autoids':[{'autoid': 'TitleBar'}]}
      callback(null, JSON.stringify(ret));
    };
} else {
    throw new Error('Unsupported platform');
}


module.exports={
    getElementInfoFromCursor,
} 