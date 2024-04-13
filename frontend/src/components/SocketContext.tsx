// WebSocketContext.js
import React, { createContext, useContext, useEffect, useState, useRef } from 'react';
import config from './utils';

const WebSocketContext = createContext(null);

export const WebSocketProvider = ({ children }) => {
  const { socketURL } = config;
  const [socket, setSocket] = useState(null);
  const messageHandlers = useRef(new Map()); // 使用 useRef 来存储处理函数

  useEffect(() => {
    const ws = new WebSocket(socketURL);

    ws.onopen = () => {
      console.log("WebSocket Connected");
    };

    ws.onmessage = (event) => {
      const message = JSON.parse(event.data);
      // 调用所有注册的处理器
      messageHandlers.current.forEach((handler, token) => {
        if (message.token === token) {
          handler(message);
        }
      });
    };

    ws.onerror = (event) => {
      console.error("WebSocket error: ", event);
    };

    ws.onclose = () => {
      console.log("WebSocket Disconnected");
      setSocket(null);
    };

    setSocket(ws);

    return () => {
      ws.close();
    };
  }, [socketURL]);

  const socket_sendMessage = (token, message) => {
    if (socket && socket.readyState === WebSocket.OPEN) {
      socket.send(JSON.stringify({token: token, message: message}));
    } else {
      console.error("WebSocket is not connected.");
    }
  };

  // 添加消息处理器
  const socket_addMessageHandler = (token, handler) => {
    messageHandlers.current.set(token, handler);
  };

  // 移除消息处理器
  const socket_removeMessageHandler = (token) => {
    messageHandlers.current.delete(token);
  };

  return (
    <WebSocketContext.Provider value={{ socket_sendMessage, socket_addMessageHandler, socket_removeMessageHandler }}>
      {children}
    </WebSocketContext.Provider>
  );
};

export const useWebSocket = () => useContext(WebSocketContext);