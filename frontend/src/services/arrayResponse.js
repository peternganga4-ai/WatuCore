export function arrayResponse(value, label) {
  if (Array.isArray(value)) return value;
  if (value && typeof value === 'object' && Array.isArray(value.items)) return value.items;
  throw new TypeError(`${label} response must be an array or contain an items array.`);
}

export function objectResponse(value, label) {
  if (value && typeof value === 'object' && !Array.isArray(value)) return value;
  throw new TypeError(`${label} response must be an object.`);
}
