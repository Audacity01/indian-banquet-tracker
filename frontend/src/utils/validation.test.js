import { describe, expect, it } from 'vitest';
import { validateBid, validateCost, validateEvent, validateVendor } from './validation';

describe('validateBid', () => {
  it('needs an event, a vendor and a positive amount for a new bid', () => {
    expect(validateBid({ event_id: '', vendor_id: '', bid_amount: '0' })).toEqual({
      event_id: 'Select an event',
      vendor_id: 'Select a vendor',
      bid_amount: 'Bid amount must be greater than 0',
    });
  });

  it('does not ask for the event and vendor when editing', () => {
    expect(validateBid({ bid_amount: '125000' }, { isEdit: true })).toEqual({});
  });

  it('rejects more than two decimals', () => {
    expect(validateBid({ event_id: 1, vendor_id: 2, bid_amount: '10.505' })).toEqual({
      bid_amount: 'Use at most two decimals',
    });
  });
});

describe('validateCost', () => {
  const base = { event_id: 1, category: 'Venue', estimated_amount: '', actual_amount: '' };

  it('needs an estimated or an actual amount', () => {
    expect(validateCost(base).estimated_amount).toBe('Enter an estimated or an actual amount');
    expect(validateCost({ ...base, actual_amount: '500' })).toEqual({});
  });

  it('rejects negative amounts', () => {
    expect(validateCost({ ...base, estimated_amount: '-1', actual_amount: '10' })).toEqual({
      estimated_amount: 'Cannot be negative',
    });
  });
});

describe('validateEvent and validateVendor', () => {
  it('require a name', () => {
    expect(validateEvent({ name: ' ', event_date: '', budget: 0, guest_count: 0 })).toEqual({
      name: 'Event name is required',
      event_date: 'Date is required',
    });
    expect(validateVendor({ name: '', rating: 0 })).toEqual({ name: 'Vendor name is required' });
  });

  it('check the vendor contact details and rating', () => {
    expect(validateVendor({ name: 'A', email: 'nope', phone: 'call me', rating: 6 })).toEqual({
      email: 'Invalid email format',
      phone: 'Invalid phone number',
      rating: 'Rating must be 0 to 5',
    });
  });
});
