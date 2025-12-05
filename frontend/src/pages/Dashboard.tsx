import React, { useState, useEffect } from 'react';
import { UserList } from '../components/UserList';
import { UserLimitForm } from '../components/UserLimitForm';
import { ConfigPanel } from '../components/ConfigPanel';
import { UserStatsModal } from '../components/UserStatsModal';
import { apiService, UserStats } from '../services/api';

export const Dashboard: React.FC = () => {
  const [users, setUsers] = useState<UserStats[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [editingUserId, setEditingUserId] = useState<string | null>(null);
  const [showConfig, setShowConfig] = useState(false);
  const [syncing, setSyncing] = useState(false);
  const [statsUserId, setStatsUserId] = useState<string | null>(null);

  useEffect(() => {
    loadUsers();
  }, []);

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

  const handleSaveLimit = async (userId: string, limit: number) => {
    await apiService.updateUserLimit(userId, limit);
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

  return (
    <div className="min-h-screen bg-gray-50 py-8">
      {statsUser && (
        <UserStatsModal user={statsUser} onClose={handleCloseStats} />
      )}
      
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="mb-6 flex justify-between items-center">
          <h1 className="text-3xl font-bold text-gray-900">Управление лимитами токенов</h1>
          <div className="space-x-3">
            <button
              onClick={handleSync}
              disabled={syncing}
              className="px-4 py-2 text-sm font-medium text-white bg-blue-600 rounded-md hover:bg-blue-700 disabled:opacity-50"
            >
              {syncing ? 'Синхронизация...' : 'Синхронизировать пользователей'}
            </button>
            <button
              onClick={() => setShowConfig(!showConfig)}
              className="px-4 py-2 text-sm font-medium text-gray-700 bg-white border border-gray-300 rounded-md hover:bg-gray-50"
            >
              {showConfig ? 'Скрыть настройки' : 'Настройки'}
            </button>
          </div>
        </div>

        {showConfig && (
          <div className="mb-6">
            <ConfigPanel onConfigUpdated={loadUsers} />
          </div>
        )}

        {editingUser && (
          <div className="mb-6">
            <UserLimitForm
              userId={editingUser.user_id}
              userName={editingUser.name || editingUser.email}
              currentLimit={editingUser.monthly_limit}
              onSave={(limit) => handleSaveLimit(editingUser.user_id, limit)}
              onCancel={handleCancelEdit}
            />
          </div>
        )}

        {error && (
          <div className="mb-6 p-4 bg-red-50 border border-red-200 rounded-md text-red-700">
            {error}
          </div>
        )}

        {loading ? (
          <div className="text-center py-12">
            <p className="text-gray-500">Загрузка пользователей...</p>
          </div>
        ) : users.length === 0 ? (
          <div className="text-center py-12">
            <p className="text-gray-500">Пользователи не найдены</p>
          </div>
        ) : (
          <UserList
            users={users}
            onEditLimit={handleEditLimit}
            onViewStats={handleViewStats}
          />
        )}
      </div>
    </div>
  );
};

