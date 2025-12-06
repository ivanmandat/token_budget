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
    <div className="fixed inset-0 bg-black bg-opacity-50 dark:bg-opacity-70 flex items-center justify-center z-50" onClick={onClose}>
      <div 
        className="bg-white dark:bg-gray-800 rounded-lg shadow-xl max-w-4xl w-full max-h-[90vh] overflow-y-auto m-4 transition-colors"
        onClick={(e) => e.stopPropagation()}
      >
        <div className="p-6">
          <div className="flex justify-between items-center mb-4">
            <div>
              <h2 className="text-2xl font-bold text-gray-900 dark:text-gray-100">
                Статистика: {user.name || user.email}
              </h2>
              <p className="text-sm text-gray-500 dark:text-gray-400 dark:text-gray-500">{user.email}</p>
            </div>
            <button
              onClick={onClose}
              className="text-gray-400 dark:text-gray-500 hover:text-gray-600 dark:hover:text-gray-300"
            >
              <svg className="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" />
              </svg>
            </button>
          </div>

          <div className="mb-6">
            <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
              Период (дней):
            </label>
            <select
              value={days}
              onChange={(e) => setDays(parseInt(e.target.value, 10))}
              className="px-3 py-2 border border-gray-300 dark:border-gray-600 rounded-md bg-white dark:bg-gray-700 text-gray-900 dark:text-gray-100"
            >
              <option value={7}>7 дней</option>
              <option value={30}>30 дней</option>
              <option value={90}>90 дней</option>
              <option value={365}>365 дней</option>
            </select>
          </div>

          {error && (
            <div className="mb-6 p-4 bg-red-50 dark:bg-red-900/30 border border-red-200 dark:border-red-800 rounded-md text-red-700 dark:text-red-400">
              {error}
            </div>
          )}

          {loading ? (
            <div className="text-center py-12">
              <p className="text-gray-500 dark:text-gray-400 dark:text-gray-500">Загрузка статистики...</p>
            </div>
          ) : stats ? (
            <>
              <div className="mb-6 grid grid-cols-1 md:grid-cols-3 gap-4">
                <div className="bg-gray-50 dark:bg-gray-700 p-4 rounded-lg transition-colors">
                  <h3 className="text-sm font-medium text-gray-500 dark:text-gray-400 mb-2">Текущий месяц</h3>
                  <p className="text-2xl font-bold text-green-600 dark:text-green-400">
                    ${(stats.summary?.current_month?.total_cost || 0).toFixed(4)}
                  </p>
                  <p className="text-sm text-gray-500 dark:text-gray-400 dark:text-gray-500">потрачено</p>
                  <p className="text-sm text-gray-500 dark:text-gray-400 mt-2">
                    Запросов: {stats.summary?.current_month?.request_count || 0}
                  </p>
                  <p className="text-xs text-gray-400 dark:text-gray-500 mt-1">
                    Токенов: {(stats.summary?.current_month?.total_tokens || 0).toLocaleString('ru-RU')}
                  </p>
                </div>

                <div className="bg-gray-50 dark:bg-gray-700 p-4 rounded-lg transition-colors">
                  <h3 className="text-sm font-medium text-gray-500 dark:text-gray-400 mb-2">Последние 30 дней</h3>
                  <p className="text-2xl font-bold text-blue-600 dark:text-blue-400">
                    ${(stats.summary?.last_30_days?.total_cost || 0).toFixed(4)}
                  </p>
                  <p className="text-sm text-gray-500 dark:text-gray-400 dark:text-gray-500">потрачено</p>
                  <p className="text-sm text-gray-500 dark:text-gray-400 mt-2">
                    Запросов: {stats.summary?.last_30_days?.request_count || 0}
                  </p>
                  <p className="text-xs text-gray-400 dark:text-gray-500 mt-1">
                    Токенов: {(stats.summary?.last_30_days?.total_tokens || 0).toLocaleString('ru-RU')}
                  </p>
                </div>

                <div className="bg-gray-50 dark:bg-gray-700 p-4 rounded-lg transition-colors">
                  <h3 className="text-sm font-medium text-gray-500 dark:text-gray-400 mb-2">Месячный бюджет</h3>
                  <p className="text-2xl font-bold text-gray-900 dark:text-gray-100">
                    ${user.monthly_budget.toFixed(2)}
                  </p>
                  <p className="text-sm text-gray-500 dark:text-gray-400 dark:text-gray-500">бюджет</p>
                  <p className="text-sm text-gray-500 mt-2">
                    Использовано: {user.usage_percentage.toFixed(2)}%
                  </p>
                  <p className="text-xs text-gray-400 mt-1">
                    Осталось: ${(user.monthly_budget - user.current_month_spent).toFixed(2)}
                  </p>
                </div>
              </div>

              {stats.daily_stats.length > 0 ? (
                <>
                  <div className="mb-6">
                    <h3 className="text-lg font-semibold text-gray-900 mb-4">
                      📊 Расходы по дням
                    </h3>
                    <StatsChart data={stats.daily_stats} />
                  </div>
                  
                  {stats.model_stats && stats.model_stats.length > 0 && (
                    <div className="mb-6">
                      <h3 className="text-lg font-semibold text-gray-900 mb-4">
                        🤖 Использование по моделям
                      </h3>
                      <div className="bg-white dark:bg-gray-800 border border-gray-200 dark:border-gray-700 rounded-lg overflow-hidden">
                        <table className="min-w-full divide-y divide-gray-200">
                          <thead className="bg-gray-50 dark:bg-gray-700">
                            <tr>
                              <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">
                                Модель
                              </th>
                              <th className="px-6 py-3 text-right text-xs font-medium text-gray-500 uppercase">
                                Запросов
                              </th>
                              <th className="px-6 py-3 text-right text-xs font-medium text-gray-500 uppercase">
                                Токенов
                              </th>
                              <th className="px-6 py-3 text-right text-xs font-medium text-gray-500 uppercase">
                                Стоимость
                              </th>
                              <th className="px-6 py-3 text-right text-xs font-medium text-gray-500 uppercase">
                                % бюджета
                              </th>
                            </tr>
                          </thead>
                          <tbody className="bg-white dark:bg-gray-800 divide-y divide-gray-200 dark:divide-gray-700">
                            {stats.model_stats.map((modelStat) => {
                              const percentage = (modelStat.total_cost / user.monthly_budget * 100);
                              return (
                                <tr key={modelStat.model_name} className="hover:bg-gray-50 dark:hover:bg-gray-700">
                                  <td className="px-6 py-4 whitespace-nowrap">
                                    <code className="text-sm font-medium text-gray-900 bg-gray-100 px-2 py-1 rounded">
                                      {modelStat.model_name || 'Unknown'}
                                    </code>
                                  </td>
                                  <td className="px-6 py-4 whitespace-nowrap text-right text-sm text-gray-500 dark:text-gray-400 dark:text-gray-500">
                                    {modelStat.request_count}
                                  </td>
                                  <td className="px-6 py-4 whitespace-nowrap text-right text-sm text-gray-500 dark:text-gray-400 dark:text-gray-500">
                                    {modelStat.total_tokens.toLocaleString('ru-RU')}
                                  </td>
                                  <td className="px-6 py-4 whitespace-nowrap text-right text-sm font-semibold text-green-600">
                                    ${modelStat.total_cost.toFixed(4)}
                                  </td>
                                  <td className="px-6 py-4 whitespace-nowrap text-right text-sm text-gray-500 dark:text-gray-400 dark:text-gray-500">
                                    {percentage.toFixed(2)}%
                                  </td>
                                </tr>
                              );
                            })}
                          </tbody>
                        </table>
                      </div>
                    </div>
                  )}
                </>
              ) : (
                <div className="bg-gray-50 p-6 rounded-lg text-center">
                  <p className="text-gray-500 dark:text-gray-400 dark:text-gray-500">Нет данных за выбранный период</p>
                </div>
              )}
            </>
          ) : (
            <div className="text-center py-12">
              <p className="text-gray-500 dark:text-gray-400 dark:text-gray-500">Статистика не найдена</p>
            </div>
          )}
        </div>
      </div>
    </div>
  );
};

