import {
  AreaChart, Area, BarChart, Bar, LineChart, Line, PieChart, Pie, Cell,
  RadarChart, Radar, PolarGrid, PolarAngleAxis, PolarRadiusAxis,
  XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, Legend,
} from 'recharts';
import ChartTooltip from './ChartTooltip';

export const CHART_COLORS = ['#5B2BEF', '#A78BFA', '#241B63', '#16A36A', '#F59E0B', '#3B82F6', '#EF4444', '#8B7FE8'];

const axis = {
  tick: { fontSize: 11.5, fill: '#77758F' },
  axisLine: false,
  tickLine: false,
};

const grid = { stroke: '#F0EDF8', strokeDasharray: '3 3', vertical: false };

export function TrendArea({ data, dataKey = 'value', xKey = 'label', color = '#5B2BEF', height = 240, formatter, name }) {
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
        <YAxis {...axis} width={54} />
        <Tooltip content={<ChartTooltip formatter={formatter} />} cursor={{ stroke: '#DDD8EE' }} />
        <Area
          type="monotone" dataKey={dataKey} name={name || dataKey} stroke={color} strokeWidth={2.4}
          fill={`url(#grad-${dataKey})`} dot={false} activeDot={{ r: 4, strokeWidth: 2, stroke: '#fff' }}
        />
      </AreaChart>
    </ResponsiveContainer>
  );
}

export function GroupedBar({ data, keys = [], xKey = 'label', height = 260, stacked = false, formatter }) {
  return (
    <ResponsiveContainer width="100%" height={height}>
      <BarChart data={data} margin={{ top: 6, right: 8, left: -18, bottom: 0 }} barGap={4}>
        <CartesianGrid {...grid} />
        <XAxis dataKey={xKey} {...axis} dy={6} />
        <YAxis {...axis} width={54} />
        <Tooltip content={<ChartTooltip formatter={formatter} />} cursor={{ fill: '#FBFAFE' }} />
        <Legend iconType="circle" iconSize={7} wrapperStyle={{ fontSize: 12, paddingTop: 8 }} />
        {keys.map((k, i) => (
          <Bar
            key={k.key} dataKey={k.key} name={k.label} fill={k.color || CHART_COLORS[i]} stackId={stacked ? 'a' : undefined}
            radius={stacked ? [0, 0, 0, 0] : [5, 5, 0, 0]} maxBarSize={34}
          />
        ))}
      </BarChart>
    </ResponsiveContainer>
  );
}

export function SimpleLine({ data, dataKey = 'value', xKey = 'label', color = '#241B63', height = 240, formatter }) {
  return (
    <ResponsiveContainer width="100%" height={height}>
      <LineChart data={data} margin={{ top: 6, right: 10, left: -18, bottom: 0 }}>
        <CartesianGrid {...grid} />
        <XAxis dataKey={xKey} {...axis} dy={6} />
        <YAxis {...axis} width={54} />
        <Tooltip content={<ChartTooltip formatter={formatter} />} />
        <Line type="monotone" dataKey={dataKey} stroke={color} strokeWidth={2.6} dot={false} activeDot={{ r: 4 }} />
      </LineChart>
    </ResponsiveContainer>
  );
}

export function Donut({ data, height = 240, innerRadius = 62, outerRadius = 88, showLegend = true, formatter }) {
  return (
    <ResponsiveContainer width="100%" height={height}>
      <PieChart>
        <Pie data={data} dataKey="value" nameKey="label" innerRadius={innerRadius} outerRadius={outerRadius} paddingAngle={2} stroke="none">
          {data.map((d, i) => (
            <Cell key={d.label} fill={d.color || CHART_COLORS[i % CHART_COLORS.length]} />
          ))}
        </Pie>
        <Tooltip content={<ChartTooltip formatter={formatter} />} />
        {showLegend && <Legend iconType="circle" iconSize={7} wrapperStyle={{ fontSize: 12 }} />}
      </PieChart>
    </ResponsiveContainer>
  );
}

export function Bars({ data, dataKey = 'value', xKey = 'label', height = 240, color = '#5B2BEF', formatter, horizontal = false }) {
  return (
    <ResponsiveContainer width="100%" height={height}>
      <BarChart data={data} layout={horizontal ? 'vertical' : 'horizontal'} margin={{ top: 6, right: 12, left: horizontal ? 8 : -18, bottom: 0 }}>
        <CartesianGrid {...grid} horizontal={!horizontal} vertical={horizontal} />
        {horizontal ? (
          <>
            <XAxis type="number" {...axis} />
            <YAxis type="category" dataKey={xKey} {...axis} width={110} />
          </>
        ) : (
          <>
            <XAxis dataKey={xKey} {...axis} dy={6} />
            <YAxis {...axis} width={54} />
          </>
        )}
        <Tooltip content={<ChartTooltip formatter={formatter} />} cursor={{ fill: '#FBFAFE' }} />
        <Bar dataKey={dataKey} fill={color} radius={horizontal ? [0, 5, 5, 0] : [5, 5, 0, 0]} maxBarSize={30} />
      </BarChart>
    </ResponsiveContainer>
  );
}

export function SkillRadar({ data, keys = [], height = 260 }) {
  return (
    <ResponsiveContainer width="100%" height={height}>
      <RadarChart data={data} outerRadius="72%">
        <PolarGrid stroke="#ECE9F6" />
        <PolarAngleAxis dataKey="label" tick={{ fontSize: 11, fill: '#77758F' }} />
        <PolarRadiusAxis tick={{ fontSize: 10, fill: '#A5A2BC' }} axisLine={false} domain={[0, 5]} />
        {keys.map((k, i) => (
          <Radar key={k.key} dataKey={k.key} name={k.label} stroke={k.color || CHART_COLORS[i]} fill={k.color || CHART_COLORS[i]} fillOpacity={0.18} strokeWidth={2} />
        ))}
        <Tooltip content={<ChartTooltip />} />
      </RadarChart>
    </ResponsiveContainer>
  );
}
