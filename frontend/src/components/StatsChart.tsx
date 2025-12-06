import React from 'react';
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer } from 'recharts';
import { UsageStat } from '../services/api';

interface StatsChartProps {
  data: UsageStat[];
}

export const StatsChart: React.FC<StatsChartProps> = ({ data }) => {
  const isDark = document.documentElement.classList.contains('dark');
  
  // Группируем данные по дате, суммируя стоимость и токены
  const chartData = data.reduce((acc, item) => {
    const date = item.date;
    const existing = acc.find((d) => d.date === date);
    if (existing) {
      existing.cost += item.total_cost || 0;
      existing.tokens += item.total_tokens || 0;
    } else {
      acc.push({ 
        date, 
        cost: item.total_cost || 0,
        tokens: item.total_tokens || 0
      });
    }
    return acc;
  }, [] as { date: string; cost: number; tokens: number }[]);

  // Сортируем по дате
  chartData.sort((a, b) => a.date.localeCompare(b.date));

  const formatDate = (dateStr: string): string => {
    const date = new Date(dateStr);
    return date.toLocaleDateString('ru-RU', { day: '2-digit', month: '2-digit' });
  };

  return (
    <div className="bg-white dark:bg-gray-800 p-6 rounded-lg border border-gray-200 dark:border-gray-700 transition-colors">
      <ResponsiveContainer width="100%" height={300}>
        <LineChart data={chartData}>
          <CartesianGrid strokeDasharray="3 3" stroke={isDark ? '#4b5563' : '#e5e7eb'} />
          <XAxis
            dataKey="date"
            tickFormatter={formatDate}
            angle={-45}
            textAnchor="end"
            height={80}
            stroke={isDark ? '#9ca3af' : '#6b7280'}
            tick={{ fill: isDark ? '#d1d5db' : '#6b7280' }}
          />
          <YAxis 
            yAxisId="left"
            tickFormatter={(value) => `$${value.toFixed(3)}`}
            label={{ value: 'Стоимость (USD)', angle: -90, position: 'insideLeft', fill: isDark ? '#d1d5db' : '#6b7280' }}
            stroke={isDark ? '#9ca3af' : '#6b7280'}
            tick={{ fill: isDark ? '#d1d5db' : '#6b7280' }}
          />
          <YAxis 
            yAxisId="right" 
            orientation="right"
            tickFormatter={(value) => value.toLocaleString('ru-RU')}
            label={{ value: 'Токены', angle: 90, position: 'insideRight', fill: isDark ? '#d1d5db' : '#6b7280' }}
            stroke={isDark ? '#9ca3af' : '#6b7280'}
            tick={{ fill: isDark ? '#d1d5db' : '#6b7280' }}
          />
          <Tooltip
            formatter={(value: number, name: string) => {
              if (name === 'Стоимость') {
                return [`$${value.toFixed(6)}`, name];
              }
              return [value.toLocaleString('ru-RU'), name];
            }}
            labelFormatter={(label) => formatDate(label)}
            contentStyle={{
              backgroundColor: isDark ? '#1f2937' : '#ffffff',
              border: `1px solid ${isDark ? '#4b5563' : '#e5e7eb'}`,
              borderRadius: '6px',
              color: isDark ? '#f3f4f6' : '#111827'
            }}
            labelStyle={{ color: isDark ? '#d1d5db' : '#6b7280' }}
          />
          <Legend 
            wrapperStyle={{ color: isDark ? '#d1d5db' : '#6b7280' }}
          />
          <Line
            yAxisId="left"
            type="monotone"
            dataKey="cost"
            stroke={isDark ? '#34d399' : '#10B981'}
            strokeWidth={3}
            name="Стоимость"
            dot={{ r: 4, fill: isDark ? '#34d399' : '#10B981' }}
          />
          <Line
            yAxisId="right"
            type="monotone"
            dataKey="tokens"
            stroke={isDark ? '#818cf8' : '#6366F1'}
            strokeWidth={2}
            name="Токены"
            dot={{ r: 3, fill: isDark ? '#818cf8' : '#6366F1' }}
            strokeDasharray="5 5"
          />
        </LineChart>
      </ResponsiveContainer>
    </div>
  );
};

