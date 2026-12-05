import { describe, expect, it } from 'vitest';
import { edit, fields } from './universeModel';
import type { RequestData } from './types';

const request = {
  assumptions: {
    market: { initial_monthly_demand: { value: 10, confidence: 0.8, rationale: 'Source', evidence_ids: [] }, evidence: [] },
    evidence: [],
  },
} as unknown as RequestData;

describe('parallel universe model helpers', () => {
  it('defines a stable set of editable financial fields', () => {
    expect(fields.length).toBeGreaterThan(10);
    expect(fields.some((field) => field[1] === 'average_order_value')).toBe(true);
  });
  it('edits a copied universe and marks the changed assumption hypothetical', () => {
    const field = fields.find((item) => item[1] === 'initial_monthly_demand');
    if (!field) throw new Error('Demand field is missing');
    const universe = { name: 'Baseline', request };
    const changed = edit(universe, field, 25);
    expect(changed.request.assumptions.market.initial_monthly_demand.value).toBe(25);
    expect(request.assumptions.market.initial_monthly_demand.value).toBe(10);
    expect(changed.request.assumptions.market.initial_monthly_demand.confidence).toBe(0);
  });
});
