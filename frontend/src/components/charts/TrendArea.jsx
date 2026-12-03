import { AreaChart, Area, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer } from 'recharts';
import ChartTooltip from './ChartTooltip';
import { axis, grid, valueAxis } from './chartTheme';

export function TrendArea({
  data, dataKey = 'value', xKey = 'label', color = '#5B2BEF', height = 240, formatter, name,
}) {
  return (
    <ResponsiveContainer width="100%" height={height}>
      <AreaChart data={data} margin={{ top: 6, right: 8, left: -18, bottom: 0 }}>
        <defs>
          <linearGradient id={`grad-${dataKey}`} x1="0" y1="0" x2="0" y2="1">
            <stop offset="0%" stopColor={color} stopOpacity={0.28} />
            <stop offset="100%" stopColor={color} stopOpacity={0.02} />
          </linearGradient>
        </defs>
        <CartesianGrid {...grid} />
        <XAxis dataKey={xKey} {...axis} dy={6} />
        <YAxis {...valueAxis} width={54} />
        <Tooltip content={<ChartTooltip formatter={formatter} />} cursor={{ stroke: '#DDD8EE' }} />
        <Area
          type="monotone" dataKey={dataKey} name={name || dataKey} stroke={color} strokeWidth={2.4}
          fill={`url(#grad-${dataKey})`} dot={false} activeDot={{ r: 4, strokeWidth: 2, stroke: '#fff' }}
        />
      </AreaChart>
    </ResponsiveContainer>
  );
}
