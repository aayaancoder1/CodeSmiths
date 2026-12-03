import React from 'react'
import ReactDOM from 'react-dom/client'
import AppRoutes from './routes/AppRoutes.jsx'
import './index.css'
import { ToastProvider } from './context/ToastContext.jsx'
import { ThemeProvider } from './theme/ThemeProvider.jsx'
import { SessionProvider } from './context/SessionContext.jsx'

ReactDOM.createRoot(document.getElementById('root')).render(
  <React.StrictMode>
    <ThemeProvider>
      <ToastProvider>
        <SessionProvider><AppRoutes /></SessionProvider>
      </ToastProvider>
    </ThemeProvider>
  </React.StrictMode>,
)
