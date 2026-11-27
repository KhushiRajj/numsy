import React from 'react';
import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  Tooltip,
  ResponsiveContainer,
  Cell,
  LabelList,
} from 'recharts';

const ProbabilityChart = ({ probabilities, predictedDigit, isDark = false }) => {
  if (!probabilities) return null;

  const data = Object.keys(probabilities)
    .sort((a, b) => Number(a) - Number(b))
    .map((digit) => {
      const probPercent = Number((probabilities[digit] * 100).toFixed(1));
      return {
        digit,
        probability: probPercent,
        label: `${probPercent}%`,
        isPredicted: Number(digit) === Number(predictedDigit),
      };
    });

  const inactiveFill = isDark ? '#374151' : '#D1D5DB';
  const activeFill = isDark ? '#6366F1' : '#4F46E5';
  const tickColor = isDark ? '#D1D5DB' : '#374151';
  const labelColor = isDark ? '#9CA3AF' : '#4B5563';

  return (
    <div className="rounded-xl border border-gray-200 dark:border-gray-800 bg-white dark:bg-gray-900 p-6 transition-colors">
      <div className="flex items-center justify-between mb-4">
        <h3 className="text-sm font-semibold text-gray-900 dark:text-white">
          Probability Distribution (0–9)
        </h3>
        <span className="text-xs text-gray-500 dark:text-gray-400">Softmax Output</span>
      </div>

      <div className="w-full h-[290px]">
        <ResponsiveContainer width="100%" height="100%">
          <BarChart
            data={data}
            layout="vertical"
            margin={{ top: 4, right: 44, left: 4, bottom: 4 }}
          >
            <XAxis
              type="number"
              domain={[0, 100]}
              hide
            />
            <YAxis
              type="category"
              dataKey="digit"
              width={24}
              axisLine={false}
              tickLine={false}
              tick={{ fill: tickColor, fontSize: 13, fontWeight: 500 }}
            />
            <Tooltip
              cursor={{ fill: isDark ? '#1F2937' : '#F9FAFB' }}
              formatter={(value) => [`${value}%`, 'Probability']}
              labelFormatter={(label) => `Digit ${label}`}
              contentStyle={{
                borderRadius: '8px',
                border: `1px solid ${isDark ? '#374151' : '#E5E7EB'}`,
                backgroundColor: isDark ? '#111827' : '#FFFFFF',
                color: isDark ? '#F9FAFB' : '#111827',
                fontSize: '12px',
              }}
              itemStyle={{ color: isDark ? '#E5E7EB' : '#111827' }}
            />
            <Bar dataKey="probability" radius={[0, 4, 4, 0]} barSize={18}>
              {data.map((entry) => (
                <Cell
                  key={`cell-${entry.digit}`}
                  fill={entry.isPredicted ? activeFill : inactiveFill}
                />
              ))}
              <LabelList
                dataKey="label"
                position="right"
                style={{ fill: labelColor, fontSize: 11, fontWeight: 500 }}
              />
            </Bar>
          </BarChart>
        </ResponsiveContainer>
      </div>
    </div>
  );
};

export default ProbabilityChart;
