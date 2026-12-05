import { describe, expect, it } from 'vitest';
import { mascotOutcome } from './mascotOutcome';
import type { RequestData, Result } from './types';

const request = {
  overrides: { capital: null },
  assumptions: {
    capital: { initial_capital: { value: 100 }, setup_cost: { value: 0 } },
    idea_assessment: null,
  },
} as unknown as RequestData;
const makeResult = (profit: number, survival: number) => {
  const scenario = { revenue: [100], cost: [50], profit: [profit] };
  return {
    scenarios: { best: scenario, realistic: scenario, worst: scenario },
    kpis: {
      realistic: { runway_months: null },
      survival_probability: survival,
    },
  } as unknown as Result;
};

describe('mascot outcome', () => {
  it('reports a loss when the selected forecast is negative', () => {
    expect(mascotOutcome(request, makeResult(-10, 0.9), 'realistic').mood).toBe('loss');
  });
  it('reports elevated risk when simulated survival is low', () => {
    const outcome = mascotOutcome(request, makeResult(20, 0.4), 'realistic');
    expect(outcome.mood).toBe('risk');
    expect(outcome.highRisk).toBe(true);
  });
});
