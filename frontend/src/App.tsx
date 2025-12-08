import React from 'react';
import { Dashboard } from './pages/Dashboard';
import { AuthProvider } from './contexts/AuthContext';
import './App.css';

function App() {
  // Простая навигация через hash
  const hash = window.location.hash;
  
  if (hash.startsWith('#/user/')) {
    const userId = hash.replace('#/user/', '');
    // Для простоты используем Dashboard с модальным окном статистики
    // В полной версии можно добавить роутинг
    return (
      <AuthProvider>
        <Dashboard />
      </AuthProvider>
    );
  }

  return (
    <AuthProvider>
      <Dashboard />
    </AuthProvider>
  );
}

export default App;

