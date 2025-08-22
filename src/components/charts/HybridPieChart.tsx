import React from 'react';
import { PieChart as RechartsPieChart, Pie, Cell, ResponsiveContainer } from 'recharts';
import { useTheme } from '../../contexts/ThemeContext';

interface ChartData {
  name: string;
  value: number;
  color: string;
  label?: string;
  glowColor?: string;
}

interface EnhancedPieChartProps {
  data: ChartData[];
  height?: number;
}

// Beautiful Enhanced Pie Chart Component with glow effects and legend
const EnhancedPieChart: React.FC<{ data: ChartData[]; height: number }> = ({ data, height }) => {
  const { isDarkMode } = useTheme();
  const [hoveredIndex, setHoveredIndex] = React.useState<number | null>(null);
  
  return (
    <div 
      style={{ 
        width: '100%',
        height,
        display: 'flex',
        justifyContent: 'center',
        alignItems: 'center',
        position: 'relative'
      }}
    >
      <ResponsiveContainer width="100%" height={height}>
        <RechartsPieChart>
          <Pie
            data={data}
            cx="50%"
            cy="50%"
            outerRadius={Math.min(height * 0.45, 120)}
            dataKey="value"
            stroke="none"
            strokeWidth={0}
            onMouseEnter={(_, index) => setHoveredIndex(index)}
            onMouseLeave={() => setHoveredIndex(null)}
          >
            {data.map((entry, index) => (
              <Cell 
                key={`cell-${index}`} 
                fill={hoveredIndex === index ? `${entry.color}F0` : `${entry.color}40`}
                stroke={entry.glowColor || entry.color}
                strokeWidth={3}
                style={{
                  filter: `
                    drop-shadow(0px 8px 16px ${entry.glowColor || entry.color}60)
                    drop-shadow(0px 4px 8px ${entry.glowColor || entry.color}40)
                    drop-shadow(0px 0px 20px ${entry.glowColor || entry.color}30)
                    drop-shadow(0px 0px 40px ${entry.glowColor || entry.color}20)
                    drop-shadow(0px 0px 60px ${entry.glowColor || entry.color}10)
                  `,
                  opacity: hoveredIndex === index ? 1.5 : 0.8,
                  strokeDasharray: 'none',
                  backdropFilter: 'blur(2px)',
                  transform: hoveredIndex === index ? 'scale(1.1) translateZ(10px)' : 'scale(1)',
                  transformOrigin: 'center',
                  transition: 'all 0.3s ease-in-out',
                  cursor: 'pointer'
                }}
              />
            ))}
          </Pie>
        </RechartsPieChart>
      </ResponsiveContainer>
      
        {/* Enhanced Legend */}
        <div 
          className={`absolute bottom-6 left-6 p-3 rounded-lg ${
            isDarkMode ? 'bg-slate-800/90' : 'bg-white/90'
          } backdrop-blur-md border ${
            isDarkMode ? 'border-slate-600' : 'border-slate-200'
          }`}
          style={{
            boxShadow: '0 8px 32px rgba(0, 0, 0, 0.1)',
            zIndex: 10
          }}
        >
          <div className={`text-xs font-semibold mb-2 ${isDarkMode ? 'text-white' : 'text-slate-900'}`}>
            Distribution
          </div>
          {data.map((item, index) => (
            <div 
              key={index} 
              className="flex items-center gap-2 text-xs mb-1 cursor-pointer transition-all duration-300"
              onMouseEnter={() => setHoveredIndex(index)}
              onMouseLeave={() => setHoveredIndex(null)}
              style={{
                transform: hoveredIndex === index ? 'scale(1.05)' : 'scale(1)',
                opacity: hoveredIndex === index ? 1 : 0.8
              }}
            >
              <div 
                className="w-3 h-3 rounded-sm shadow-sm transition-all duration-300" 
                style={{ 
                  backgroundColor: hoveredIndex === index ? item.color : `${item.color}80`,
                  boxShadow: hoveredIndex === index 
                    ? `0 0 12px ${item.glowColor || item.color}, 0 0 24px ${item.glowColor || item.color}50`
                    : `0 0 8px ${item.glowColor || item.color}50`,
                  transform: hoveredIndex === index ? 'scale(1.2)' : 'scale(1)'
                }}
              />
              <span 
                className={`transition-all duration-300 ${
                  hoveredIndex === index 
                    ? (isDarkMode ? 'text-white font-semibold' : 'text-slate-900 font-semibold')
                    : (isDarkMode ? 'text-slate-200' : 'text-slate-700')
                }`}
              >
                {item.name}: {item.value}%
              </span>
            </div>
          ))}
        </div>
      </div>
    );
  };

  export const HybridPieChart: React.FC<EnhancedPieChartProps> = ({ 
    data, 
    height = 192 
  }) => {
    return <EnhancedPieChart data={data} height={height} />;
  };

  export default HybridPieChart;
