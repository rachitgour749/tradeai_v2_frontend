import React, { createContext, useContext, useState, useCallback, useMemo } from 'react';
import { X, CheckCircle2, AlertCircle, AlertTriangle, Info } from 'lucide-react';

const NotificationContext = createContext(null);

export const useNotification = () => {
  const context = useContext(NotificationContext);
  if (!context) {
    throw new Error('useNotification must be used within a NotificationProvider');
  }
  return context;
};

let globalToast = {
  success: () => console.warn('NotificationProvider not initialized'),
  error: () => console.warn('NotificationProvider not initialized'),
  warn: () => console.warn('NotificationProvider not initialized'),
  info: () => console.warn('NotificationProvider not initialized'),
};

export const toast = {
  success: (msg, dur) => globalToast.success(msg, dur),
  error: (msg, dur) => globalToast.error(msg, dur),
  warn: (msg, dur) => globalToast.warn(msg, dur),
  warning: (msg, dur) => globalToast.warn(msg, dur), // alias for compatibility
  info: (msg, dur) => globalToast.info(msg, dur),
};

export const NotificationProvider = ({ children }) => {
  const [notifications, setNotifications] = useState([]);

  const removeNotification = useCallback((id) => {
    setNotifications((prev) => prev.filter((n) => n.id !== id));
  }, []);

  const showNotification = useCallback((message, type = 'info', duration = 3500) => {
    const id = Date.now() + Math.random();
    setNotifications((prev) => [...prev, { id, message, type, duration }]);

    if (duration !== Infinity) {
      setTimeout(() => {
        removeNotification(id);
      }, duration);
    }
  }, [removeNotification]);

  // Initialize global toast
  useMemo(() => {
    globalToast.success = (msg, dur) => showNotification(msg, 'success', dur);
    globalToast.error = (msg, dur) => showNotification(msg, 'error', dur);
    globalToast.warn = (msg, dur) => showNotification(msg, 'warning', dur);
    globalToast.info = (msg, dur) => showNotification(msg, 'info', dur);
  }, [showNotification]);

  return (
    <NotificationContext.Provider value={globalToast}>
      {children}
      <div className="fixed top-16 right-4 z-[9999] flex flex-col gap-3 pointer-events-none">
        {notifications.map((n) => (
          <NotificationItem 
            key={n.id} 
            notification={n} 
            onClose={() => removeNotification(n.id)} 
          />
        ))}
      </div>
    </NotificationContext.Provider>
  );
};

const NotificationItem = ({ notification, onClose }) => {
  const { message, type } = notification;

  const config = {
    success: {
      bg: 'bg-emerald-50',
      border: 'border-emerald-200',
      text: 'text-emerald-800',
      icon: <CheckCircle2 className="w-5 h-5 text-emerald-500" />,
    },
    error: {
      bg: 'bg-rose-50',
      border: 'border-rose-200',
      text: 'text-rose-800',
      icon: <AlertCircle className="w-5 h-5 text-rose-500" />,
    },
    warning: {
      bg: 'bg-amber-50',
      border: 'border-amber-200',
      text: 'text-amber-800',
      icon: <AlertTriangle className="w-5 h-5 text-amber-500" />,
    },
    info: {
      bg: 'bg-sky-50',
      border: 'border-sky-200',
      text: 'text-sky-800',
      icon: <Info className="w-5 h-5 text-sky-500" />,
    },
  };

  const { bg, border, text, icon } = config[type] || config.info;

  return (
    <div className={`
      pointer-events-auto
      flex items-start gap-3 p-4 min-w-[320px] max-w-[450px]
      rounded-xl border shadow-lg backdrop-blur-md
      notification-item-animation
      ${bg} ${border} ${text}
    `}>
      <style>{`
        @keyframes notification-slide-in {
          from { transform: translateX(100%); opacity: 0; }
          to { transform: translateX(0); opacity: 1; }
        }
        .notification-item-animation {
          animation: notification-slide-in 0.3s ease-out forwards;
        }
      `}</style>
      <div className="flex-shrink-0 mt-0.5">{icon}</div>
      <div className="flex-1 text-sm font-medium leading-relaxed">{message}</div>
      <button 
        onClick={onClose}
        className="flex-shrink-0 p-1 hover:bg-black/5 rounded-md transition-colors"
      >
        <X className="w-4 h-4 opacity-50 hover:opacity-100" />
      </button>
    </div>
  );
};
