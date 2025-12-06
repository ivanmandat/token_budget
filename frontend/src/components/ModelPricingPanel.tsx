import React, { useState, useEffect } from 'react';
import { apiService, ModelPricing, CreateModelPricingRequest } from '../services/api';

export const ModelPricingPanel: React.FC = () => {
  const [pricing, setPricing] = useState<ModelPricing[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [showAddForm, setShowAddForm] = useState(false);
  const [editingId, setEditingId] = useState<number | null>(null);
  const [isDark, setIsDark] = useState(document.documentElement.classList.contains('dark'));

  // Следим за изменениями темы
  useEffect(() => {
    const observer = new MutationObserver(() => {
      setIsDark(document.documentElement.classList.contains('dark'));
    });
    observer.observe(document.documentElement, { attributes: true, attributeFilter: ['class'] });
    return () => observer.disconnect();
  }, []);

  // Form state
  const [formData, setFormData] = useState<CreateModelPricingRequest>({
    model_pattern: '',
    input_price_per_1m: 0,
    output_price_per_1m: 0,
    priority: 100,
    description: null,
  });

  useEffect(() => {
    loadPricing();
  }, []);

  const loadPricing = async () => {
    try {
      setLoading(true);
      const data = await apiService.getModelPricing();
      setPricing(data);
      setError(null);
    } catch (err) {
      setError('Ошибка загрузки цен моделей');
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    try {
      if (editingId) {
        await apiService.updateModelPricing(editingId, formData);
      } else {
        await apiService.createModelPricing(formData);
      }
      await loadPricing();
      resetForm();
    } catch (err) {
      alert('Ошибка сохранения цен');
      console.error(err);
    }
  };

  const handleEdit = (price: ModelPricing) => {
    setFormData({
      model_pattern: price.model_pattern,
      input_price_per_1m: price.input_price_per_1m,
      output_price_per_1m: price.output_price_per_1m,
      priority: price.priority,
      description: price.description,
    });
    setEditingId(price.id);
    setShowAddForm(true);
  };

  const handleDelete = async (id: number) => {
    if (!confirm('Удалить это правило?')) return;
    try {
      await apiService.deleteModelPricing(id);
      await loadPricing();
    } catch (err) {
      alert('Ошибка удаления');
      console.error(err);
    }
  };

  const toggleActive = async (price: ModelPricing) => {
    try {
      await apiService.updateModelPricing(price.id, { is_active: !price.is_active });
      await loadPricing();
    } catch (err) {
      alert('Ошибка обновления статуса');
      console.error(err);
    }
  };

  const resetForm = () => {
    setFormData({
      model_pattern: '',
      input_price_per_1m: 0,
      output_price_per_1m: 0,
      priority: 100,
      description: null,
    });
    setEditingId(null);
    setShowAddForm(false);
  };

  const formatPrice = (price: number) => {
    return `$${price.toFixed(2)}`;
  };

  const formatAvgPrice = (inputPrice: number, outputPrice: number) => {
    const avg = (inputPrice + outputPrice) / 2;
    return formatPrice(avg);
  };

  if (loading) return <div style={{ padding: '20px' }} className="text-gray-900 dark:text-gray-100">Загрузка цен моделей...</div>;

  return (
    <div style={{ 
      backgroundColor: isDark ? '#1f2937' : '#ffffff', 
      borderRadius: '8px', 
      padding: '24px', 
      boxShadow: isDark ? '0 2px 8px rgba(0,0,0,0.3)' : '0 2px 8px rgba(0,0,0,0.1)',
      marginBottom: '20px',
      transition: 'all 0.3s'
    }}>
      <div style={{ 
        display: 'flex', 
        justifyContent: 'space-between', 
        alignItems: 'center', 
        marginBottom: '20px' 
      }}>
        <h3 style={{ margin: 0, fontSize: '20px', fontWeight: 600, color: isDark ? '#f3f4f6' : '#111827' }}>
          💰 Цены моделей
        </h3>
        <button
          onClick={() => setShowAddForm(!showAddForm)}
          style={{
            padding: '8px 16px',
            backgroundColor: showAddForm ? '#6c757d' : '#007bff',
            color: 'white',
            border: 'none',
            borderRadius: '4px',
            cursor: 'pointer',
            fontSize: '14px'
          }}
        >
          {showAddForm ? 'Отмена' : '+ Добавить правило'}
        </button>
      </div>

      {error && (
        <div style={{ 
          padding: '12px', 
          backgroundColor: '#f8d7da', 
          color: '#721c24', 
          borderRadius: '4px', 
          marginBottom: '16px' 
        }}>
          {error}
        </div>
      )}

      {showAddForm && (
        <form onSubmit={handleSubmit} style={{ 
          backgroundColor: isDark ? '#374151' : '#f8f9fa', 
          padding: '20px', 
          borderRadius: '6px', 
          marginBottom: '20px',
          transition: 'background-color 0.3s'
        }}>
          <h4 style={{ marginTop: 0 }}>{editingId ? 'Редактировать' : 'Добавить'} правило</h4>
          
          <div style={{ marginBottom: '12px' }}>
            <label style={{ display: 'block', marginBottom: '4px', fontWeight: 500 }}>
              Паттерн модели *
            </label>
            <input
              type="text"
              value={formData.model_pattern}
              onChange={(e) => setFormData({ ...formData, model_pattern: e.target.value })}
              placeholder="gpt-4*, deepseek-*, ollama/*"
              required
              style={{
                width: '100%',
                padding: '8px',
                border: '1px solid #ced4da',
                borderRadius: '4px',
                fontSize: '14px'
              }}
            />
            <small style={{ color: '#6c757d' }}>
              Примеры: gpt-4*, deepseek-*, ollama/* (используйте * для wildcard)
            </small>
          </div>

          <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '12px', marginBottom: '12px' }}>
            <div>
              <label style={{ display: 'block', marginBottom: '4px', fontWeight: 500 }}>
                Input цена ($ за 1M токенов) *
              </label>
              <input
                type="number"
                step="0.01"
                value={formData.input_price_per_1m}
                onChange={(e) => setFormData({ 
                  ...formData, 
                  input_price_per_1m: parseFloat(e.target.value) || 0 
                })}
                required
                style={{
                  width: '100%',
                  padding: '8px',
                  border: '1px solid #ced4da',
                  borderRadius: '4px',
                  fontSize: '14px'
                }}
              />
              <small style={{ color: '#6c757d' }}>
                Цена за входные токены
              </small>
            </div>

            <div>
              <label style={{ display: 'block', marginBottom: '4px', fontWeight: 500 }}>
                Output цена ($ за 1M токенов) *
              </label>
              <input
                type="number"
                step="0.01"
                value={formData.output_price_per_1m}
                onChange={(e) => setFormData({ 
                  ...formData, 
                  output_price_per_1m: parseFloat(e.target.value) || 0 
                })}
                required
                style={{
                  width: '100%',
                  padding: '8px',
                  border: '1px solid #ced4da',
                  borderRadius: '4px',
                  fontSize: '14px'
                }}
              />
              <small style={{ color: '#6c757d' }}>
                Цена за выходные токены
              </small>
            </div>
          </div>

          <div style={{ marginBottom: '12px' }}>
            <label style={{ display: 'block', marginBottom: '4px', fontWeight: 500 }}>
              Приоритет (чем БОЛЬШЕ - тем выше) 🔢
            </label>
            <input
              type="number"
              value={formData.priority}
              onChange={(e) => setFormData({ ...formData, priority: parseInt(e.target.value) })}
              style={{
                width: '100%',
                padding: '8px',
                border: '1px solid #ced4da',
                borderRadius: '4px',
                fontSize: '14px'
              }}
            />
            <small style={{ color: '#6c757d' }}>
              При совпадении нескольких паттернов выбирается правило с БОЛЬШИМ приоритетом (100 &gt; 50 &gt; 1)
            </small>
          </div>

          <div style={{ marginBottom: '12px' }}>
            <label style={{ display: 'block', marginBottom: '4px', fontWeight: 500 }}>
              Описание
            </label>
            <input
              type="text"
              value={formData.description || ''}
              onChange={(e) => setFormData({ ...formData, description: e.target.value || null })}
              placeholder="Краткое описание модели"
              style={{
                width: '100%',
                padding: '8px',
                border: '1px solid #ced4da',
                borderRadius: '4px',
                fontSize: '14px'
              }}
            />
          </div>

          <div style={{ display: 'flex', gap: '8px' }}>
            <button
              type="submit"
              style={{
                padding: '8px 16px',
                backgroundColor: '#28a745',
                color: 'white',
                border: 'none',
                borderRadius: '4px',
                cursor: 'pointer',
                fontSize: '14px'
              }}
            >
              {editingId ? 'Сохранить' : 'Создать'}
            </button>
            <button
              type="button"
              onClick={resetForm}
              style={{
                padding: '8px 16px',
                backgroundColor: '#6c757d',
                color: 'white',
                border: 'none',
                borderRadius: '4px',
                cursor: 'pointer',
                fontSize: '14px'
              }}
            >
              Отмена
            </button>
          </div>
        </form>
      )}

      <table style={{ 
        width: '100%', 
        borderCollapse: 'collapse',
        fontSize: '14px',
        backgroundColor: isDark ? '#374151' : '#ffffff',
        color: isDark ? '#f3f4f6' : '#111827',
        transition: 'all 0.3s'
      }}>
        <thead>
          <tr style={{ 
            backgroundColor: isDark ? '#4b5563' : '#f8f9fa', 
            borderBottom: isDark ? '2px solid #6b7280' : '2px solid #dee2e6',
            transition: 'all 0.3s'
          }}>
            <th style={{ padding: '12px', textAlign: 'left' }}>Статус</th>
            <th style={{ padding: '12px', textAlign: 'left' }}>Паттерн модели</th>
            <th style={{ padding: '12px', textAlign: 'right' }}>Input ($/1M)</th>
            <th style={{ padding: '12px', textAlign: 'right' }}>Output ($/1M)</th>
            <th style={{ padding: '12px', textAlign: 'right' }}>Средняя</th>
            <th style={{ padding: '12px', textAlign: 'center' }}>Приоритет</th>
            <th style={{ padding: '12px', textAlign: 'left' }}>Описание</th>
            <th style={{ padding: '12px', textAlign: 'center' }}>Действия</th>
          </tr>
        </thead>
        <tbody>
          {pricing.length === 0 ? (
            <tr>
              <td colSpan={8} style={{ padding: '20px', textAlign: 'center', color: '#6c757d' }}>
                Нет правил. Добавьте первое правило!
              </td>
            </tr>
          ) : (
            pricing
              .sort((a, b) => b.priority - a.priority)
              .map((price) => (
                <tr key={price.id} style={{ 
                  borderBottom: isDark ? '1px solid #4b5563' : '1px solid #dee2e6',
                  transition: 'background-color 0.2s'
                }}>
                  <td style={{ padding: '12px' }}>
                    <button
                      onClick={() => toggleActive(price)}
                      style={{
                        padding: '4px 8px',
                        backgroundColor: price.is_active ? '#28a745' : '#dc3545',
                        color: 'white',
                        border: 'none',
                        borderRadius: '4px',
                        cursor: 'pointer',
                        fontSize: '12px'
                      }}
                    >
                      {price.is_active ? 'Вкл' : 'Выкл'}
                    </button>
                  </td>
                  <td style={{ padding: '12px' }}>
                    <code style={{ 
                      backgroundColor: isDark ? '#4b5563' : '#f8f9fa',
                      color: isDark ? '#fbbf24' : '#1f2937',
                      padding: '2px 6px', 
                      borderRadius: '3px',
                      fontSize: '13px',
                      fontWeight: 500
                    }}>
                      {price.model_pattern}
                    </code>
                  </td>
                  <td style={{ padding: '12px', textAlign: 'right', fontFamily: 'monospace' }}>
                    {formatPrice(price.input_price_per_1m)}
                  </td>
                  <td style={{ padding: '12px', textAlign: 'right', fontFamily: 'monospace' }}>
                    {formatPrice(price.output_price_per_1m)}
                  </td>
                  <td style={{ padding: '12px', textAlign: 'right', fontFamily: 'monospace', fontWeight: 500 }}>
                    {formatAvgPrice(price.input_price_per_1m, price.output_price_per_1m)}
                  </td>
                  <td style={{ padding: '12px', textAlign: 'center' }}>
                    <span style={{ 
                      backgroundColor: isDark ? '#4b5563' : '#e9ecef',
                      color: isDark ? '#a5f3fc' : '#1f2937',
                      padding: '2px 8px', 
                      borderRadius: '12px',
                      fontSize: '12px',
                      fontWeight: 500
                    }}>
                      {price.priority}
                    </span>
                  </td>
                  <td style={{ padding: '12px', color: isDark ? '#d1d5db' : '#6c757d', fontSize: '13px' }}>
                    {price.description || '—'}
                  </td>
                  <td style={{ padding: '12px' }}>
                    <div style={{ display: 'flex', gap: '6px', justifyContent: 'center' }}>
                      <button
                        onClick={() => handleEdit(price)}
                        style={{
                          padding: '6px 12px',
                          backgroundColor: '#007bff',
                          color: 'white',
                          border: 'none',
                          borderRadius: '4px',
                          cursor: 'pointer',
                          fontSize: '12px',
                          minWidth: '80px'
                        }}
                      >
                        Изменить
                      </button>
                      <button
                        onClick={() => handleDelete(price.id)}
                        style={{
                          padding: '6px 12px',
                          backgroundColor: '#dc3545',
                          color: 'white',
                          border: 'none',
                          borderRadius: '4px',
                          cursor: 'pointer',
                          fontSize: '12px',
                          minWidth: '80px'
                        }}
                      >
                        Удалить
                      </button>
                    </div>
                  </td>
                </tr>
              ))
          )}
        </tbody>
      </table>

      <div style={{ 
        marginTop: '16px', 
        padding: '12px', 
        backgroundColor: isDark ? '#1e3a5f' : '#e7f3ff', 
        borderRadius: '4px',
        fontSize: '13px',
        color: isDark ? '#93c5fd' : '#004085',
        transition: 'all 0.3s'
      }}>
        <strong>💡 Как это работает (как в Cursor):</strong>
        <ul style={{ marginTop: '8px', marginBottom: 0, paddingLeft: '20px' }}>
          <li><strong>Цены за 1M токенов</strong> — стоимость указывается отдельно для input и output токенов</li>
          <li><strong>Бюджет в долларах</strong> — пользователю выделяется месячный бюджет (например, $20)</li>
          <li><strong>Списание</strong> — при каждом запросе списывается: (input_tokens × input_price + output_tokens × output_price) / 1,000,000</li>
          <li><strong>Бесплатные модели</strong> — установите $0.00 для обоих цен (например, Ollama)</li>
          <li><strong>Приоритет:</strong> БОЛЬШЕЕ значение = выше приоритет (100 проверяется раньше 50 раньше 1)</li>
          <li><strong>Паттерн *</strong> — универсальный fallback с низким приоритетом (1) для неизвестных моделей</li>
        </ul>
      </div>

      <div style={{ 
        marginTop: '12px', 
        padding: '12px', 
        backgroundColor: isDark ? '#78350f' : '#fff3cd', 
        borderRadius: '4px',
        fontSize: '13px',
        color: isDark ? '#fde68a' : '#856404',
        transition: 'all 0.3s'
      }}>
        <strong>📊 Примеры актуальных цен (декабрь 2025):</strong>
        <ul style={{ marginTop: '8px', marginBottom: 0, paddingLeft: '20px' }}>
          <li>GPT-5.1: <strong>$3/$12</strong> — Новейшая модель OpenAI</li>
          <li>GPT-5-nano: <strong>$0.05/$0.40</strong> — Самая дешевая GPT! ⭐</li>
          <li>Claude Opus 4.1: <strong>$15/$75</strong> — Премиум качество</li>
          <li>Claude Sonnet 4: <strong>$3/$15</strong> — Сбалансированная</li>
          <li>DeepSeek-R1: <strong>$0.55/$2.19</strong> — Лучшая цена для reasoning 🔥</li>
          <li>Gemini 3.0 Pro: <strong>$5/$25</strong> — Флагман Google</li>
          <li>Gemini Flash-Lite: <strong>$0.10/$0.40</strong> — Супер быстрая!</li>
          <li>Ollama: <strong>$0/$0</strong> — Бесплатно! 💚</li>
        </ul>
      </div>
    </div>
  );
};

