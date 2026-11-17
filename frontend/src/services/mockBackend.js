// A stand-in for the Flask API.
// Every service function below is async and shaped like a real HTTP call so that
// switching to `http.get('/employees')` later is a one-line change per function.

const LATENCY = 260;

const wait = (payload, ms = LATENCY) =>
  new Promise((resolve) => setTimeout(() => resolve(structuredCloneSafe(payload)), ms));

function structuredCloneSafe(value) {
  try {
    return typeof structuredClone === 'function' ? structuredClone(value) : JSON.parse(JSON.stringify(value));
  } catch {
    return value;
  }
}

export const withLatency = (fn, ms = LATENCY) =>
  (...args) => new Promise((resolve) => setTimeout(() => resolve(fn(...args)), ms));

export { wait };
