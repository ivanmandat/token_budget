import React, { useState, useEffect } from 'react';
import { apiService, ConfigResponse } from '../services/api';

interface ConfigPanelProps {
  onConfigUpdated?: () => void;
}

export const ConfigPanel: React.FC<ConfigPanelProps> = ({ onConfigUpdated }) => {
  const [config, setConfig] = useState<ConfigResponse | null>(null);
  const [budget, setBudget] = useState('');
  const [loading, setLoading] = useState(false);
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [success, setSuccess] = useState(false);

  useEffect(() => {
    loadConfig();
  }, []);

  const loadConfig = async () => {
    setLoading(true);
    setError(null);
    try {
      const data = await apiService.getConfig();
      setConfig(data);
      setBudget(data.default_monthly_budget.toString());
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Ошибка при загрузке конфигурации');
    } finally {
      setLoading(false);
    }
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError(null);
    setSuccess(false);

    const budgetValue = parseFloat(budget);
    if (isNaN(budgetValue) || budgetValue < 0) {
      setError('Бюджет должен быть неотрицательным числом');
      return;
    }

    setSaving(true);
    try {
      await apiService.updateConfig(budgetValue);
      setSuccess(true);
      await loadConfig();
      if (onConfigUpdated) {
        onConfigUpdated();
      }
      setTimeout(() => setSuccess(false), 3000);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Ошибка при сохранении');
    } finally {
      setSaving(false);
    }
  };

  if (loading) {
    return (
      <div className="bg-white p-6 rounded-lg shadow-md">
        <p>Загрузка конфигурации...</p>
      </div>
    );
  }

  return (
    <div className="bg-white p-6 rounded-lg shadow-md">
      <h3 className="text-lg font-medium mb-4">Настройки системы</h3>
      <form onSubmit={handleSubmit}>
        <div className="mb-4">
          <label htmlFor="defaultBudget" className="block text-sm font-medium text-gray-700 mb-2">
            Дефолтный месячный бюджет для новых пользователей (USD)
          </label>
          <input
            type="number"
            step="0.01"
            id="defaultBudget"
            value={budget}
            onChange={(e) => setBudget(e.target.value)}
            className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-indigo-500"
            min="0"
            required
          />
          <p className="mt-1 text-sm text-gray-500">
            Этот бюджет будет автоматически установлен для всех новых пользователей (например, $20.00)
          </p>
        </div>

        {error && (
          <div className="mb-4 p-3 bg-red-50 border border-red-200 rounded-md text-red-700 text-sm">
            {error}
          </div>
        )}

        {success && (
          <div className="mb-4 p-3 bg-green-50 border border-green-200 rounded-md text-green-700 text-sm">
            Конфигурация успешно обновлена!
          </div>
        )}

        <div className="flex justify-end">
          <button
            type="submit"
            className="px-4 py-2 text-sm font-medium text-white bg-indigo-600 rounded-md hover:bg-indigo-700 disabled:opacity-50"
            disabled={saving}
          >
            {saving ? 'Сохранение...' : 'Сохранить'}
          </button>
        </div>
      </form>
    </div>
  );
};

