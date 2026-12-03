import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer } from 'recharts';
import ChartTooltip from './ChartTooltip';
import { axis, grid, valueAxis } from './chartTheme';

export function SimpleLine({
  data, dataKey = 'value', xKey = 'label', color = '#241B63', height = 240, formatter,
}) {
  return (
    <ResponsiveContainer width="100%" height={height}>
      <LineChart data={data} margin={{ top: 6, right: 10, left: -18, bottom: 0 }}>
        <CartesianGrid {...grid} />
        <XAxis dataKey={xKey} {...axis} dy={6} />
        <YAxis {...valueAxis} width={54} />
        <Tooltip content={<ChartTooltip formatter={formatter} />} />
        <Line type="monotone" dataKey={dataKey} stroke={color} strokeWidth={2.6} dot={false}
          activeDot={{ r: 4 }} />
      </LineChart>
    </ResponsiveContainer>
  );
}
