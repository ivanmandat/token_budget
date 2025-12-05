import React, { useState, useEffect } from 'react';
import { StatsChart } from '../components/StatsChart';
import { apiService, UserStatsResponse } from '../services/api';

interface UserDetailProps {
  userId?: string;
}

export const UserDetail: React.FC<UserDetailProps> = ({ userId: propUserId }) => {
  // Получаем userId из hash или пропсов
  const hash = window.location.hash;
  const userIdFromHash = hash.startsWith('#/user/') ? hash.replace('#/user/', '') : null;
  const userId = propUserId || userIdFromHash;
  const [stats, setStats] = useState<UserStatsResponse | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [days, setDays] = useState(30);

  useEffect(() => {
    if (userId) {
      loadStats();
    }
  }, [userId, days]);

  const loadStats = async () => {
    if (!userId) return;

    setLoading(true);
    setError(null);
    try {
      const data = await apiService.getUserStats(userId, days);
      setStats(data);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Ошибка при загрузке статистики');
    } finally {
      setLoading(false);
    }
  };

  if (!userId) {
    return <div>Пользователь не указан</div>;
  }

  return (
    <div className="min-h-screen bg-gray-50 py-8">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="mb-6">
          <button
            onClick={() => (window.location.href = '#/')}
            className="text-blue-600 hover:text-blue-800 mb-4"
          >
            ← Назад к списку
          </button>
          <h1 className="text-3xl font-bold text-gray-900">Статистика пользователя: {userId}</h1>
        </div>

        <div className="mb-6">
          <label className="block text-sm font-medium text-gray-700 mb-2">
            Период (дней):
          </label>
          <select
            value={days}
            onChange={(e) => setDays(parseInt(e.target.value, 10))}
            className="px-3 py-2 border border-gray-300 rounded-md"
          >
            <option value={7}>7 дней</option>
            <option value={30}>30 дней</option>
            <option value={90}>90 дней</option>
            <option value={365}>365 дней</option>
          </select>
        </div>

        {error && (
          <div className="mb-6 p-4 bg-red-50 border border-red-200 rounded-md text-red-700">
            {error}
          </div>
        )}

        {loading ? (
          <div className="text-center py-12">
            <p className="text-gray-500">Загрузка статистики...</p>
          </div>
        ) : stats ? (
          <>
            <div className="mb-6 grid grid-cols-1 md:grid-cols-2 gap-6">
              <div className="bg-white p-6 rounded-lg shadow-md">
                <h3 className="text-lg font-medium mb-4">Текущий месяц</h3>
                <div className="space-y-2">
                  <p>
                    <span className="font-medium">Токенов использовано:</span>{' '}
                    {stats.summary.current_month.total_tokens?.toLocaleString('ru-RU') || 0}
                  </p>
                  <p>
                    <span className="font-medium">Запросов:</span>{' '}
                    {stats.summary.current_month.request_count || 0}
                  </p>
                  <p>
                    <span className="font-medium">Моделей использовано:</span>{' '}
                    {stats.summary.current_month.models_count || 0}
                  </p>
                </div>
              </div>

              <div className="bg-white p-6 rounded-lg shadow-md">
                <h3 className="text-lg font-medium mb-4">Последние 30 дней</h3>
                <div className="space-y-2">
                  <p>
                    <span className="font-medium">Токенов использовано:</span>{' '}
                    {stats.summary.last_30_days.total_tokens?.toLocaleString('ru-RU') || 0}
                  </p>
                  <p>
                    <span className="font-medium">Запросов:</span>{' '}
                    {stats.summary.last_30_days.request_count || 0}
                  </p>
                </div>
              </div>
            </div>

            <StatsChart data={stats.daily_stats} />
          </>
        ) : (
          <div className="text-center py-12">
            <p className="text-gray-500">Статистика не найдена</p>
          </div>
        )}
      </div>
    </div>
  );
};

