import React from 'react';
import { PieChart, Pie, Cell, ResponsiveContainer, Legend, Tooltip } from 'recharts';
import './SkillMatchChart.css';

const SkillMatchChart = ({ matchedSkills, missingSkills, extraSkills }) => {
  const data = [
    { name: 'Matched Skills', value: matchedSkills.length, color: '#10b981' },
    { name: 'Missing Skills', value: missingSkills.length, color: '#ef4444' },
    { name: 'Extra Skills', value: Math.min(extraSkills.length, 20), color: '#f59e0b' }
  ].filter(item => item.value > 0);

  if (data.length === 0) {
    return <div className="chart-placeholder">No skill data available</div>;
  }

  return (
    <div className="skill-chart-container">
      <ResponsiveContainer width="100%" height={300}>
        <PieChart>
          <Pie
            data={data}
            cx="50%"
            cy="50%"
            labelLine={false}
            label={({ name, percent }) => `${name}: ${(percent * 100).toFixed(0)}%`}
            outerRadius={80}
            fill="#8884d8"
            dataKey="value"
          >
            {data.map((entry, index) => (
              <Cell key={`cell-${index}`} fill={entry.color} />
            ))}
          </Pie>
          <Tooltip />
          <Legend />
        </PieChart>
      </ResponsiveContainer>
    </div>
  );
};

export default SkillMatchChart;