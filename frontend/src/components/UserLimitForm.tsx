import React, { useState } from 'react';

interface UserLimitFormProps {
  userId: string;
  userName?: string;
  currentLimit: number;
  onSave: (budget: number) => Promise<void>;
  onCancel: () => void;
}

export const UserLimitForm: React.FC<UserLimitFormProps> = ({
  userId,
  userName,
  currentLimit,
  onSave,
  onCancel,
}) => {
  const [budget, setBudget] = useState(currentLimit.toString());
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError(null);

    const budgetValue = parseFloat(budget);
    if (isNaN(budgetValue) || budgetValue < 0) {
      setError('Бюджет должен быть неотрицательным числом');
      return;
    }

    setLoading(true);
    try {
      await onSave(budgetValue);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Ошибка при сохранении');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="bg-white dark:bg-gray-800 p-6 rounded-lg shadow-md transition-colors">
      <h3 className="text-lg font-medium mb-4 text-gray-900 dark:text-gray-100">
        Изменить бюджет для {userName || userId}
      </h3>
      <form onSubmit={handleSubmit}>
        <div className="mb-4">
          <label htmlFor="budget" className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
            Месячный бюджет (USD)
          </label>
          <input
            type="number"
            step="0.01"
            id="budget"
            value={budget}
            onChange={(e) => setBudget(e.target.value)}
            className="w-full px-3 py-2 border border-gray-300 dark:border-gray-600 rounded-md focus:outline-none focus:ring-2 focus:ring-indigo-500 bg-white dark:bg-gray-700 text-gray-900 dark:text-gray-100"
            min="0"
            required
          />
          <p className="mt-1 text-sm text-gray-500 dark:text-gray-400">
            Текущий бюджет: ${currentLimit.toFixed(2)} (например: $20.00)
          </p>
        </div>

        {error && (
          <div className="mb-4 p-3 bg-red-50 dark:bg-red-900/30 border border-red-200 dark:border-red-800 rounded-md text-red-700 dark:text-red-400 text-sm">
            {error}
          </div>
        )}

        <div className="flex justify-end space-x-3">
          <button
            type="button"
            onClick={onCancel}
            className="px-4 py-2 text-sm font-medium text-gray-700 dark:text-gray-300 bg-gray-100 dark:bg-gray-700 rounded-md hover:bg-gray-200 dark:hover:bg-gray-600"
            disabled={loading}
          >
            Отмена
          </button>
          <button
            type="submit"
            className="px-4 py-2 text-sm font-medium text-white bg-indigo-600 dark:bg-indigo-700 rounded-md hover:bg-indigo-700 dark:hover:bg-indigo-600 disabled:opacity-50"
            disabled={loading}
          >
            {loading ? 'Сохранение...' : 'Сохранить'}
          </button>
        </div>
      </form>
    </div>
  );
};

