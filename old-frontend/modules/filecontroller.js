let getCurrentFilepath;

if (process.platform === 'win32') {
    // Windows
    const edge = require('electron-edge-js');
    getCurrentFilepath = edge.func({
        assemblyFile: './lib/win/dotnet/UIAutomationWrapper.dll',
        typeName: 'UIAutomationWrapper.FileController',
        methodName: 'get_current_filepath'
    });
} else if (process.platform === 'darwin') {
    // macOS
    getCurrentFilepath = function () {
      callback(null, "getCurrentFilepath in macos todo");
    };
} else {
    throw new Error('Unsupported platform');
}


module.exports={
    getCurrentFilepath,
} 