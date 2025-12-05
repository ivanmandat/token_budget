import React, { useState } from 'react';

interface UserLimitFormProps {
  userId: string;
  userName?: string;
  currentLimit: number;
  onSave: (limit: number) => Promise<void>;
  onCancel: () => void;
}

export const UserLimitForm: React.FC<UserLimitFormProps> = ({
  userId,
  userName,
  currentLimit,
  onSave,
  onCancel,
}) => {
  const [limit, setLimit] = useState(currentLimit.toString());
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError(null);

    const limitValue = parseInt(limit, 10);
    if (isNaN(limitValue) || limitValue < 0) {
      setError('Лимит должен быть неотрицательным числом');
      return;
    }

    setLoading(true);
    try {
      await onSave(limitValue);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Ошибка при сохранении');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="bg-white p-6 rounded-lg shadow-md">
      <h3 className="text-lg font-medium mb-4">
        Изменить лимит для {userName || userId}
      </h3>
      <form onSubmit={handleSubmit}>
        <div className="mb-4">
          <label htmlFor="limit" className="block text-sm font-medium text-gray-700 mb-2">
            Месячный лимит токенов
          </label>
          <input
            type="number"
            id="limit"
            value={limit}
            onChange={(e) => setLimit(e.target.value)}
            className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-indigo-500"
            min="0"
            required
          />
          <p className="mt-1 text-sm text-gray-500">
            Текущий лимит: {currentLimit.toLocaleString('ru-RU')} токенов
          </p>
        </div>

        {error && (
          <div className="mb-4 p-3 bg-red-50 border border-red-200 rounded-md text-red-700 text-sm">
            {error}
          </div>
        )}

        <div className="flex justify-end space-x-3">
          <button
            type="button"
            onClick={onCancel}
            className="px-4 py-2 text-sm font-medium text-gray-700 bg-gray-100 rounded-md hover:bg-gray-200"
            disabled={loading}
          >
            Отмена
          </button>
          <button
            type="submit"
            className="px-4 py-2 text-sm font-medium text-white bg-indigo-600 rounded-md hover:bg-indigo-700 disabled:opacity-50"
            disabled={loading}
          >
            {loading ? 'Сохранение...' : 'Сохранить'}
          </button>
        </div>
      </form>
    </div>
  );
};

