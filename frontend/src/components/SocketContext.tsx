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
    let heartBeatTimer;

    ws.onopen = () => {
      console.log("WebSocket Connected");

      // 设置心跳定时器，每30秒发送一次心跳
      heartBeatTimer = setInterval(() => {
        if (ws.readyState === WebSocket.OPEN) {
          ws.send(JSON.stringify({ token: 'ping', message: '' }));
          console.log('Heartbeat sent');
        }
      }, 30000); // 30秒为心跳间隔，可根据需求调整
    };

    ws.onmessage = (event) => {
      const message = JSON.parse(event.data);
      // 如果服务器回应pong消息，表示连接正常
      if (message.token === 'pong') {
        console.log('Heartbeat response received');
        return;
      }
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
      clearInterval(heartBeatTimer);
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