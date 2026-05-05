// Shim to replace react-toastify with our custom Notification system
import { toast as customToast } from '../context/NotificationContext';

export const toast = customToast;

export const ToastContainer = () => null; // ToastContainer is now handled by NotificationProvider
