import { describe, expect, it } from 'vitest';
import { financial, sum, yearly } from './financial';
import type { RequestData, Result } from './types';

const series = {
  revenue: Array<number>(36).fill(100),
  cost: Array<number>(36).fill(60),
  profit: Array<number>(36).fill(40),
};
const result = {
  scenarios: { best: series, realistic: series, worst: series },
  kpis: {
    best: { runway_months: null },
    realistic: { runway_months: null },
    worst: { runway_months: 12 },
    survival_probability: 0.8,
  },
} as unknown as Result;
const request = {
  overrides: { capital: null },
  assumptions: { capital: { initial_capital: { value: 500 }, setup_cost: { value: 100 } } },
} as unknown as RequestData;

describe('financial calculations', () => {
  it('sums values without mutating the source', () => {
    const values = [1, 2, 3];
    expect(sum(values)).toBe(6);
    expect(values).toEqual([1, 2, 3]);
  });
  it('calculates revenue, cost, net result, ROI and state', () => {
    const actual = financial(request, result, 'realistic');
    expect(actual.revenue).toBe(3600);
    expect(actual.cost).toBe(2160);
    expect(actual.net).toBe(1340);
    expect(actual.roi).toBe(2.68);
    expect(actual.state).toBe('profit');
  });
  it('aggregates each 12-month period independently', () => {
    expect(yearly(result)).toEqual([
      { year: 'Year 1', best: 480, realistic: 480, worst: 480 },
      { year: 'Year 2', best: 480, realistic: 480, worst: 480 },
      { year: 'Year 3', best: 480, realistic: 480, worst: 480 },
    ]);
  });
});
