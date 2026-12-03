import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer } from 'recharts';
import ChartTooltip from './ChartTooltip';
import { axis, grid, valueAxis } from './chartTheme';

export function Bars({
  data, dataKey = 'value', xKey = 'label', height = 240, color = '#5B2BEF', formatter, horizontal = false,
}) {
  return (
    <ResponsiveContainer width="100%" height={height}>
      <BarChart
        data={data}
        layout={horizontal ? 'vertical' : 'horizontal'}
        margin={{ top: 6, right: 12, left: horizontal ? 8 : -18, bottom: 0 }}
      >
        <CartesianGrid {...grid} horizontal={!horizontal} vertical={horizontal} />
        {horizontal ? (
          <>
            <XAxis type="number" {...valueAxis} />
            <YAxis type="category" dataKey={xKey} {...axis} width={110} />
          </>
        ) : (
          <>
            <XAxis dataKey={xKey} {...axis} dy={6} />
            <YAxis {...valueAxis} width={54} />
          </>
        )}
        <Tooltip content={<ChartTooltip formatter={formatter} />} cursor={{ fill: '#FBFAFE' }} />
        <Bar dataKey={dataKey} fill={color} radius={horizontal ? [0, 5, 5, 0] : [5, 5, 0, 0]}
          maxBarSize={30} />
      </BarChart>
    </ResponsiveContainer>
  );
}
