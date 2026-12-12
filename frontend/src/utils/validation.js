// Client-side checks that mirror the API's rules, so most mistakes are caught before a request.
// Each returns an object of field -> message; an empty object means the form is valid.

const EMAIL = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
const PHONE = /^[\d\s+\-()]{7,20}$/;
const TWO_DECIMALS = /^\d+(\.\d{1,2})?$/;

const isBlank = (value) => value === undefined || value === null || String(value).trim() === '';
const amount = (value) => Number(value);
const badMoney = (value) => !TWO_DECIMALS.test(String(value).trim());

export function validateEvent(form) {
  const errors = {};
  if (isBlank(form.name)) errors.name = 'Event name is required';
  if (isBlank(form.event_date)) errors.event_date = 'Date is required';
  if (isBlank(form.budget) || amount(form.budget) < 0 || badMoney(form.budget))
    errors.budget = 'Budget must be zero or more, with at most two decimals';
  if (amount(form.guest_count) < 0 || !Number.isInteger(amount(form.guest_count)))
    errors.guest_count = 'Guest count must be a whole number, zero or more';
  return errors;
}

export function validateVendor(form) {
  const errors = {};
  if (isBlank(form.name)) errors.name = 'Vendor name is required';
  if (!isBlank(form.email) && !EMAIL.test(form.email)) errors.email = 'Invalid email format';
  if (!isBlank(form.phone) && !PHONE.test(form.phone)) errors.phone = 'Invalid phone number';
  const rating = amount(form.rating);
  if (Number.isNaN(rating) || rating < 0 || rating > 5) errors.rating = 'Rating must be 0 to 5';
  return errors;
}

export function validateBid(form, { isEdit = false } = {}) {
  const errors = {};
  if (!isEdit && isBlank(form.event_id)) errors.event_id = 'Select an event';
  if (!isEdit && isBlank(form.vendor_id)) errors.vendor_id = 'Select a vendor';
  if (isBlank(form.bid_amount) || !(amount(form.bid_amount) > 0))
    errors.bid_amount = 'Bid amount must be greater than 0';
  else if (badMoney(form.bid_amount)) errors.bid_amount = 'Use at most two decimals';
  return errors;
}

export function validateCost(form, { isEdit = false } = {}) {
  const errors = {};
  if (!isEdit && isBlank(form.event_id)) errors.event_id = 'Select an event';
  if (isBlank(form.category)) errors.category = 'Category is required';
  for (const field of ['estimated_amount', 'actual_amount']) {
    const value = isBlank(form[field]) ? 0 : form[field];
    if (amount(value) < 0) errors[field] = 'Cannot be negative';
    else if (badMoney(value)) errors[field] = 'Use at most two decimals';
  }
  if (!errors.estimated_amount && !errors.actual_amount) {
    if (!(amount(form.estimated_amount) > 0) && !(amount(form.actual_amount) > 0))
      errors.estimated_amount = 'Enter an estimated or an actual amount';
  }
  return errors;
}
