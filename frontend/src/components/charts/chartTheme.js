// Shared chart styling: the violet brand palette, axis ticks and grid lines.
import { compactNumber } from '../../utils/format.js';

export const CHART_COLORS = [
  '#5B2BEF', '#A78BFA', '#241B63', '#16A36A', '#F59E0B', '#3B82F6', '#EF4444', '#8B7FE8',
];

export const axis = {
  tick: { fontSize: 11.5, fill: '#77758F' },
  axisLine: false,
  tickLine: false,
};

// Numeric axes: 3440000 -> 3.4M, so large values fit the fixed axis width.
export const valueAxis = { ...axis, tickFormatter: compactNumber };

export const grid = { stroke: '#F0EDF8', strokeDasharray: '3 3', vertical: false };
