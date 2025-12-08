import React, { useState, useEffect, useContext } from 'react';
import { UserList } from '../components/UserList';
import { UserLimitForm } from '../components/UserLimitForm';
import { ConfigPanel } from '../components/ConfigPanel';
import { UserStatsModal } from '../components/UserStatsModal';
import { ModelPricingPanel } from '../components/ModelPricingPanel';
import { apiService, UserStats } from '../services/api';
import { AuthContext } from '../contexts/AuthContext';

export const Dashboard: React.FC = () => {
  // Auth context
  const { user, isAdmin, loading: authLoading, error: authError } = useContext(AuthContext);
  
  const [users, setUsers] = useState<UserStats[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [editingUserId, setEditingUserId] = useState<string | null>(null);
  const [showConfig, setShowConfig] = useState(false);
  const [showModelPricing, setShowModelPricing] = useState(false);
  const [syncing, setSyncing] = useState(false);
  const [statsUserId, setStatsUserId] = useState<string | null>(null);
  const [darkMode, setDarkMode] = useState(false);

  useEffect(() => {
    loadUsers();
    // Загрузка темы из localStorage
    const savedTheme = localStorage.getItem('theme');
    const isDark = savedTheme === 'dark' || (!savedTheme && window.matchMedia('(prefers-color-scheme: dark)').matches);
    setDarkMode(isDark);
    if (isDark) {
      document.documentElement.classList.add('dark');
    }
  }, []);

  const toggleDarkMode = () => {
    const newDarkMode = !darkMode;
    setDarkMode(newDarkMode);
    if (newDarkMode) {
      document.documentElement.classList.add('dark');
      localStorage.setItem('theme', 'dark');
    } else {
      document.documentElement.classList.remove('dark');
      localStorage.setItem('theme', 'light');
    }
  };

  const loadUsers = async () => {
    setLoading(true);
    setError(null);
    try {
      const data = await apiService.getUsers();
      setUsers(data);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Ошибка при загрузке пользователей');
    } finally {
      setLoading(false);
    }
  };

  const handleSync = async () => {
    setSyncing(true);
    try {
      await apiService.syncUsers();
      await loadUsers();
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Ошибка при синхронизации');
    } finally {
      setSyncing(false);
    }
  };

  const handleEditLimit = (userId: string) => {
    setEditingUserId(userId);
  };

  const handleSaveLimit = async (userId: string, budget: number) => {
    await apiService.updateUserLimit(userId, budget);
    setEditingUserId(null);
    await loadUsers();
  };

  const handleCancelEdit = () => {
    setEditingUserId(null);
  };

  const handleViewStats = (userId: string) => {
    setStatsUserId(userId);
  };

  const handleCloseStats = () => {
    setStatsUserId(null);
  };

  const editingUser = editingUserId ? users.find((u) => u.user_id === editingUserId) : null;
  const statsUser = statsUserId ? users.find((u) => u.user_id === statsUserId) : null;

  // Показать загрузку авторизации
  if (authLoading) {
    return (
      <div className="min-h-screen bg-gray-50 dark:bg-gray-900 py-8 flex items-center justify-center">
        <div className="text-center">
          <p className="text-gray-500 dark:text-gray-400">Загрузка...</p>
        </div>
      </div>
    );
  }

  // Показать ошибку авторизации
  if (authError) {
    return (
      <div className="min-h-screen bg-gray-50 dark:bg-gray-900 py-8 flex items-center justify-center">
        <div className="max-w-md mx-auto p-6 bg-red-50 dark:bg-red-900/30 border border-red-200 dark:border-red-800 rounded-lg">
          <h2 className="text-xl font-bold text-red-700 dark:text-red-400 mb-2">Ошибка авторизации</h2>
          <p className="text-red-600 dark:text-red-300 mb-4">{authError}</p>
          <p className="text-sm text-gray-600 dark:text-gray-400">
            Пожалуйста, войдите в OpenWebUI перед использованием Budget System.
          </p>
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-gray-50 dark:bg-gray-900 py-8 transition-colors">
      {statsUser && (
        <UserStatsModal user={statsUser} onClose={handleCloseStats} />
      )}
      
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="mb-6 flex justify-between items-center">
          <div>
            <h1 className="text-3xl font-bold text-gray-900 dark:text-gray-100">
              {isAdmin ? 'Управление бюджетами токенов' : 'Мой бюджет токенов'}
            </h1>
            {user && (
              <p className="text-sm text-gray-500 dark:text-gray-400 mt-1">
                {user.name || user.email} {isAdmin && '(Администратор)'}
              </p>
            )}
          </div>
          <div className="space-x-3 flex items-center">
            <button
              onClick={toggleDarkMode}
              className="px-3 py-2 text-lg border border-gray-300 dark:border-gray-600 rounded-md hover:bg-gray-100 dark:hover:bg-gray-800 transition-colors"
              title={darkMode ? 'Переключить на светлую тему' : 'Переключить на тёмную тему'}
            >
              {darkMode ? '☀️' : '🌙'}
            </button>
            
            {/* Кнопки только для админов */}
            {isAdmin && (
              <>
                <button
                  onClick={handleSync}
                  disabled={syncing}
                  className="px-4 py-2 text-sm font-medium text-white bg-blue-600 rounded-md hover:bg-blue-700 disabled:opacity-50 dark:bg-blue-700 dark:hover:bg-blue-600"
                >
                  {syncing ? 'Синхронизация...' : 'Синхронизировать пользователей'}
                </button>
                <button
                  onClick={() => setShowModelPricing(!showModelPricing)}
                  className="px-4 py-2 text-sm font-medium text-gray-700 dark:text-gray-300 bg-white dark:bg-gray-800 border border-gray-300 dark:border-gray-600 rounded-md hover:bg-gray-50 dark:hover:bg-gray-700"
                >
                  {showModelPricing ? 'Скрыть цены моделей' : 'Цены моделей'}
                </button>
                <button
                  onClick={() => setShowConfig(!showConfig)}
                  className="px-4 py-2 text-sm font-medium text-gray-700 dark:text-gray-300 bg-white dark:bg-gray-800 border border-gray-300 dark:border-gray-600 rounded-md hover:bg-gray-50 dark:hover:bg-gray-700"
                >
                  {showConfig ? 'Скрыть настройки' : 'Настройки'}
                </button>
              </>
            )}
          </div>
        </div>

        {/* Админские панели */}
        {isAdmin && showModelPricing && (
          <div className="mb-6">
            <ModelPricingPanel />
          </div>
        )}

        {isAdmin && showConfig && (
          <div className="mb-6">
            <ConfigPanel onConfigUpdated={loadUsers} />
          </div>
        )}

        {isAdmin && editingUser && (
          <div className="mb-6">
            <UserLimitForm
              userId={editingUser.user_id}
              userName={editingUser.name || editingUser.email}
              currentLimit={editingUser.monthly_budget}
              onSave={(budget) => handleSaveLimit(editingUser.user_id, budget)}
              onCancel={handleCancelEdit}
            />
          </div>
        )}

        {error && (
          <div className="mb-6 p-4 bg-red-50 dark:bg-red-900/30 border border-red-200 dark:border-red-800 rounded-md text-red-700 dark:text-red-400">
            {error}
          </div>
        )}

        {loading ? (
          <div className="text-center py-12">
            <p className="text-gray-500 dark:text-gray-400">Загрузка данных...</p>
          </div>
        ) : users.length === 0 ? (
          <div className="text-center py-12">
            <p className="text-gray-500 dark:text-gray-400">
              {isAdmin ? 'Пользователи не найдены' : 'Данные о бюджете не найдены'}
            </p>
          </div>
        ) : (
          <UserList
            users={users}
            onEditLimit={isAdmin ? handleEditLimit : undefined}
            onViewStats={handleViewStats}
          />
        )}
      </div>
    </div>
  );
};

