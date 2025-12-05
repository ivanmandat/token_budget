import React from 'react';
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer } from 'recharts';
import { UsageStat } from '../services/api';

interface StatsChartProps {
  data: UsageStat[];
}

export const StatsChart: React.FC<StatsChartProps> = ({ data }) => {
  // Группируем данные по дате, суммируя токены
  const chartData = data.reduce((acc, item) => {
    const date = item.date;
    const existing = acc.find((d) => d.date === date);
    if (existing) {
      existing.tokens += item.total_tokens;
    } else {
      acc.push({ date, tokens: item.total_tokens });
    }
    return acc;
  }, [] as { date: string; tokens: number }[]);

  // Сортируем по дате
  chartData.sort((a, b) => a.date.localeCompare(b.date));

  const formatDate = (dateStr: string): string => {
    const date = new Date(dateStr);
    return date.toLocaleDateString('ru-RU', { day: '2-digit', month: '2-digit' });
  };

  return (
    <div className="bg-white p-6 rounded-lg shadow-md">
      <h3 className="text-lg font-medium mb-4">Использование токенов по дням</h3>
      <ResponsiveContainer width="100%" height={300}>
        <LineChart data={chartData}>
          <CartesianGrid strokeDasharray="3 3" />
          <XAxis
            dataKey="date"
            tickFormatter={formatDate}
            angle={-45}
            textAnchor="end"
            height={80}
          />
          <YAxis tickFormatter={(value) => value.toLocaleString('ru-RU')} />
          <Tooltip
            formatter={(value: number) => value.toLocaleString('ru-RU')}
            labelFormatter={(label) => formatDate(label)}
          />
          <Legend />
          <Line
            type="monotone"
            dataKey="tokens"
            stroke="#4F46E5"
            strokeWidth={2}
            name="Токены"
          />
        </LineChart>
      </ResponsiveContainer>
    </div>
  );
};

