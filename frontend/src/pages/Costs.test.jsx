import { screen, waitFor, within } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { beforeEach, describe, expect, it, vi } from 'vitest';
import * as api from '../services/api';
import { renderPage } from '../test/render';
import Costs from './Costs';

vi.mock('../services/api', async (importOriginal) => ({
  ...(await importOriginal()),
  getCosts: vi.fn(),
  getAllEvents: vi.fn(),
  getAllVendors: vi.fn(),
  createCost: vi.fn(),
}));

const cost = (overrides) => ({
  id: 1,
  event_id: 1,
  vendor_id: null,
  bid_id: null,
  category: 'Other',
  description: 'Wedding cards',
  estimated_amount: 60000,
  actual_amount: 54500,
  is_paid: true,
  payment_date: '2026-12-01T10:00:00',
  event_name: 'Sharma Wedding',
  vendor_name: null,
  ...overrides,
});

beforeEach(() => {
  vi.mocked(api.getCosts).mockResolvedValue({
    items: [
      cost(),
      cost({
        id: 2,
        bid_id: 9,
        vendor_id: 2,
        category: 'Catering',
        description: 'Accepted bid from Rajwada Caterers',
        estimated_amount: 950000,
        actual_amount: 950000,
        is_paid: false,
        payment_date: null,
        vendor_name: 'Rajwada Caterers',
      }),
    ],
    total: 2,
  });
  vi.mocked(api.getAllEvents).mockResolvedValue([{ id: 1, name: 'Sharma Wedding' }]);
  vi.mocked(api.getAllVendors).mockResolvedValue([]);
  vi.mocked(api.createCost).mockResolvedValue({});
});

async function openNewCostForm(user) {
  renderPage(<Costs />);
  await user.click(await screen.findByRole('button', { name: '+ New Cost' }));
  return screen.getByRole('dialog', { name: 'New Cost' });
}

describe('Costs page', () => {
  it('totals the visible costs', async () => {
    renderPage(<Costs />);
    expect(await screen.findByText('₹10,10,000')).toBeInTheDocument(); // 60,000 + 9,50,000
  });

  it('offers no delete for a cost that came from an accepted bid', async () => {
    renderPage(<Costs />);
    const bidRow = (await screen.findByText('Accepted bid from Rajwada Caterers')).closest('tr');
    expect(within(bidRow).queryByRole('button', { name: 'Del' })).not.toBeInTheDocument();
    expect(within(bidRow).getByText('from bid')).toBeInTheDocument();
  });
});

describe('Costs form', () => {
  it('requires an event and an amount', async () => {
    const user = userEvent.setup();
    await openNewCostForm(user);

    await user.click(screen.getByRole('button', { name: 'Save Cost' }));

    expect(screen.getByText('Select an event')).toBeInTheDocument();
    expect(screen.getByText('Enter an estimated or an actual amount')).toBeInTheDocument();
    expect(api.createCost).not.toHaveBeenCalled();
  });

  it('rejects a negative amount', async () => {
    const user = userEvent.setup();
    await openNewCostForm(user);

    await user.type(screen.getByLabelText('Actual Amount (INR)'), '-500');
    await user.click(screen.getByRole('button', { name: 'Save Cost' }));

    expect(screen.getByText('Cannot be negative')).toBeInTheDocument();
    expect(api.createCost).not.toHaveBeenCalled();
  });

  it('sends a boolean is_paid and numeric amounts', async () => {
    const user = userEvent.setup();
    await openNewCostForm(user);

    await user.selectOptions(screen.getByLabelText('Event *'), 'Sharma Wedding');
    await user.selectOptions(screen.getByLabelText('Category *'), 'Venue');
    await user.type(screen.getByLabelText('Estimated Amount (INR)'), '90000');
    await user.selectOptions(screen.getByLabelText('Payment Status'), 'Paid');
    await user.click(screen.getByRole('button', { name: 'Save Cost' }));

    await waitFor(() =>
      expect(api.createCost).toHaveBeenCalledWith(
        expect.objectContaining({
          event_id: 1,
          vendor_id: null,
          category: 'Venue',
          estimated_amount: 90000,
          actual_amount: 0,
          is_paid: true,
        }),
      ),
    );
  });
});
