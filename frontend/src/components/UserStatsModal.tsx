import React, { useState, useEffect } from 'react';
import { StatsChart } from './StatsChart';
import { apiService, UserStatsResponse, UserStats } from '../services/api';

interface UserStatsModalProps {
  user: UserStats;
  onClose: () => void;
}

export const UserStatsModal: React.FC<UserStatsModalProps> = ({ user, onClose }) => {
  const [stats, setStats] = useState<UserStatsResponse | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [days, setDays] = useState(30);

  useEffect(() => {
    loadStats();
  }, [user.user_id, days]);

  const loadStats = async () => {
    setLoading(true);
    setError(null);
    try {
      const data = await apiService.getUserStats(user.user_id, days);
      setStats(data);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Ошибка при загрузке статистики');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50" onClick={onClose}>
      <div 
        className="bg-white rounded-lg shadow-xl max-w-4xl w-full max-h-[90vh] overflow-y-auto m-4"
        onClick={(e) => e.stopPropagation()}
      >
        <div className="p-6">
          <div className="flex justify-between items-center mb-4">
            <div>
              <h2 className="text-2xl font-bold text-gray-900">
                Статистика: {user.name || user.email}
              </h2>
              <p className="text-sm text-gray-500">{user.email}</p>
            </div>
            <button
              onClick={onClose}
              className="text-gray-400 hover:text-gray-600"
            >
              <svg className="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" />
              </svg>
            </button>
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
              <div className="mb-6 grid grid-cols-1 md:grid-cols-3 gap-4">
                <div className="bg-gray-50 p-4 rounded-lg">
                  <h3 className="text-sm font-medium text-gray-500 mb-2">Текущий месяц</h3>
                  <p className="text-2xl font-bold text-gray-900">
                    {(stats.summary.current_month.total_tokens || 0).toLocaleString('ru-RU')}
                  </p>
                  <p className="text-sm text-gray-500">токенов</p>
                  <p className="text-sm text-gray-500 mt-2">
                    Запросов: {stats.summary.current_month.request_count || 0}
                  </p>
                </div>

                <div className="bg-gray-50 p-4 rounded-lg">
                  <h3 className="text-sm font-medium text-gray-500 mb-2">Последние 30 дней</h3>
                  <p className="text-2xl font-bold text-gray-900">
                    {(stats.summary.last_30_days.total_tokens || 0).toLocaleString('ru-RU')}
                  </p>
                  <p className="text-sm text-gray-500">токенов</p>
                  <p className="text-sm text-gray-500 mt-2">
                    Запросов: {stats.summary.last_30_days.request_count || 0}
                  </p>
                </div>

                <div className="bg-gray-50 p-4 rounded-lg">
                  <h3 className="text-sm font-medium text-gray-500 mb-2">Текущий лимит</h3>
                  <p className="text-2xl font-bold text-gray-900">
                    {user.monthly_limit.toLocaleString('ru-RU')}
                  </p>
                  <p className="text-sm text-gray-500">токенов</p>
                  <p className="text-sm text-gray-500 mt-2">
                    Использовано: {user.usage_percentage.toFixed(2)}%
                  </p>
                </div>
              </div>

              {stats.daily_stats.length > 0 ? (
                <StatsChart data={stats.daily_stats} />
              ) : (
                <div className="bg-gray-50 p-6 rounded-lg text-center">
                  <p className="text-gray-500">Нет данных за выбранный период</p>
                </div>
              )}
            </>
          ) : (
            <div className="text-center py-12">
              <p className="text-gray-500">Статистика не найдена</p>
            </div>
          )}
        </div>
      </div>
    </div>
  );
};

