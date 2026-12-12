import { describe, expect, it } from 'vitest';
import { badgeClass, formatCompactINR, formatINR, matches, toDateTimeInput } from './format';

describe('formatINR', () => {
  it('uses Indian digit grouping', () => {
    expect(formatINR(2800000)).toBe('₹28,00,000');
  });

  it('treats missing values as zero', () => {
    expect(formatINR(undefined)).toBe('₹0');
  });
});

describe('formatCompactINR', () => {
  it.each([
    [12_000_000, '1.2Cr'],
    [2_800_000, '28L'],
    [45_000, '45K'],
    [950, '950'],
  ])('%d -> %s', (value, expected) => {
    expect(formatCompactINR(value)).toBe(expected);
  });
});

describe('helpers', () => {
  it('turns a status into a CSS class', () => {
    expect(badgeClass('In Progress')).toBe('in-progress');
  });

  it('trims an ISO timestamp for a datetime-local input', () => {
    expect(toDateTimeInput('2027-02-14T19:00:00')).toBe('2027-02-14T19:00');
    expect(toDateTimeInput(null)).toBe('');
  });

  it('matches any field, ignoring case, and everything on an empty search', () => {
    expect(matches('jai', 'Sharma Wedding', 'Jaipur')).toBe(true);
    expect(matches('pune', 'Sharma Wedding', null)).toBe(false);
    expect(matches('  ', 'anything')).toBe(true);
  });
});
