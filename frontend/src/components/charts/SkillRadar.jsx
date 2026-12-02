import {
  RadarChart, Radar, PolarGrid, PolarAngleAxis, PolarRadiusAxis, Tooltip, ResponsiveContainer,
} from 'recharts';
import ChartTooltip from './ChartTooltip';
import { CHART_COLORS } from './chartTheme';

export function SkillRadar({ data, keys = [], height = 260 }) {
  return (
    <ResponsiveContainer width="100%" height={height}>
      <RadarChart data={data} outerRadius="72%">
        <PolarGrid stroke="#ECE9F6" />
        <PolarAngleAxis dataKey="label" tick={{ fontSize: 11, fill: '#77758F' }} />
        <PolarRadiusAxis tick={{ fontSize: 10, fill: '#A5A2BC' }} axisLine={false} domain={[0, 5]} />
        {keys.map((k, i) => (
          <Radar key={k.key} dataKey={k.key} name={k.label} stroke={k.color || CHART_COLORS[i]}
            fill={k.color || CHART_COLORS[i]} fillOpacity={0.18} strokeWidth={2} />
        ))}
        <Tooltip content={<ChartTooltip />} />
      </RadarChart>
    </ResponsiveContainer>
  );
}
