import { createContext, useContext } from 'react';

/** A function (message, type = 'success' | 'error' | 'warning') that shows a toast. */
export const ToastContext = createContext(() => {});

export const useToast = () => useContext(ToastContext);
