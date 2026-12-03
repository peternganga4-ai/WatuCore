import { BarChart, Bar, Legend, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer } from 'recharts';
import ChartTooltip from './ChartTooltip';
import { CHART_COLORS, axis, grid, valueAxis } from './chartTheme';

export function GroupedBar({ data, keys = [], xKey = 'label', height = 260, stacked = false, formatter }) {
  return (
    <ResponsiveContainer width="100%" height={height}>
      <BarChart data={data} margin={{ top: 6, right: 8, left: -18, bottom: 0 }} barGap={4}>
        <CartesianGrid {...grid} />
        <XAxis dataKey={xKey} {...axis} dy={6} />
        <YAxis {...valueAxis} width={54} />
        <Tooltip content={<ChartTooltip formatter={formatter} />} cursor={{ fill: '#FBFAFE' }} />
        <Legend iconType="circle" iconSize={7} wrapperStyle={{ fontSize: 12, paddingTop: 8 }} />
        {keys.map((k, i) => (
          <Bar
            key={k.key} dataKey={k.key} name={k.label} fill={k.color || CHART_COLORS[i]}
            stackId={stacked ? 'a' : undefined}
            radius={stacked ? [0, 0, 0, 0] : [5, 5, 0, 0]} maxBarSize={34}
          />
        ))}
      </BarChart>
    </ResponsiveContainer>
  );
}
