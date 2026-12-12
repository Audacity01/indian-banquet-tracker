import { screen, waitFor } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { beforeEach, describe, expect, it, vi } from 'vitest';
import * as api from '../services/api';
import { renderPage } from '../test/render';
import Bids from './Bids';

vi.mock('../services/api', async (importOriginal) => ({
  ...(await importOriginal()),
  getBids: vi.fn(),
  getAllEvents: vi.fn(),
  getAllVendors: vi.fn(),
  createBid: vi.fn(),
  updateBid: vi.fn(),
}));

const pendingBid = {
  id: 7,
  event_id: 1,
  vendor_id: 2,
  bid_amount: 250000,
  status: 'Pending',
  description: 'Dinner for 400',
  notes: null,
  event_name: 'Sharma Wedding',
  vendor_name: 'Rajwada Caterers',
};

beforeEach(() => {
  vi.mocked(api.getBids).mockResolvedValue({ items: [pendingBid], total: 1 });
  vi.mocked(api.getAllEvents).mockResolvedValue([{ id: 1, name: 'Sharma Wedding' }]);
  vi.mocked(api.getAllVendors).mockResolvedValue([
    { id: 2, name: 'Rajwada Caterers', category: 'Catering' },
  ]);
  vi.mocked(api.createBid).mockResolvedValue({});
  vi.mocked(api.updateBid).mockResolvedValue({});
});

async function openNewBidForm(user) {
  renderPage(<Bids />);
  await user.click(await screen.findByRole('button', { name: '+ New Bid' }));
  return screen.getByRole('dialog', { name: 'New Bid' });
}

describe('Bids form', () => {
  it('shows every error and sends nothing when the form is empty', async () => {
    const user = userEvent.setup();
    await openNewBidForm(user);

    await user.click(screen.getByRole('button', { name: 'Save Bid' }));

    expect(screen.getByText('Select an event')).toBeInTheDocument();
    expect(screen.getByText('Select a vendor')).toBeInTheDocument();
    expect(screen.getByText('Bid amount must be greater than 0')).toBeInTheDocument();
    expect(api.createBid).not.toHaveBeenCalled();
  });

  it('clears a field error as soon as the field changes', async () => {
    const user = userEvent.setup();
    await openNewBidForm(user);
    await user.click(screen.getByRole('button', { name: 'Save Bid' }));

    await user.type(screen.getByLabelText('Bid Amount (INR) *'), '5');

    expect(screen.queryByText('Bid amount must be greater than 0')).not.toBeInTheDocument();
  });

  it('submits numbers, not strings, for a valid bid', async () => {
    const user = userEvent.setup();
    await openNewBidForm(user);

    await user.selectOptions(screen.getByLabelText('Event *'), 'Sharma Wedding');
    await user.selectOptions(screen.getByLabelText('Vendor *'), 'Rajwada Caterers (Catering)');
    await user.type(screen.getByLabelText('Bid Amount (INR) *'), '320000');
    await user.click(screen.getByRole('button', { name: 'Save Bid' }));

    await waitFor(() =>
      expect(api.createBid).toHaveBeenCalledWith(
        expect.objectContaining({
          event_id: 1,
          vendor_id: 2,
          bid_amount: 320000,
          status: 'Pending',
        }),
      ),
    );
    expect(screen.queryByRole('dialog')).not.toBeInTheDocument();
  });

  it("shows the API's message when a status change is refused", async () => {
    const user = userEvent.setup();
    const toast = vi.fn();
    vi.mocked(api.updateBid).mockRejectedValue({
      response: { data: { detail: 'The cost created by this bid is already paid.' } },
    });
    renderPage(<Bids />, { toast });

    await user.click(await screen.findByRole('button', { name: 'Reject' }));

    await waitFor(() =>
      expect(toast).toHaveBeenCalledWith('The cost created by this bid is already paid.', 'error'),
    );
    expect(api.updateBid).toHaveBeenCalledWith(7, { status: 'Rejected' });
  });

  it('offers Reject for a bid under negotiation too', async () => {
    const user = userEvent.setup();
    vi.mocked(api.getBids).mockResolvedValue({
      items: [{ ...pendingBid, status: 'Negotiating' }],
      total: 1,
    });
    renderPage(<Bids />);

    await user.click(await screen.findByRole('button', { name: 'Reject' }));

    await waitFor(() => expect(api.updateBid).toHaveBeenCalledWith(7, { status: 'Rejected' }));
  });
});

describe('Bids list', () => {
  it('shows an error, not the previous rows, when a filtered load fails', async () => {
    const user = userEvent.setup();
    renderPage(<Bids />);
    expect(await screen.findByText('Rajwada Caterers')).toBeInTheDocument();

    vi.mocked(api.getBids).mockRejectedValue(new Error('Network Error'));
    await user.selectOptions(screen.getByLabelText('Filter by status'), 'Accepted');

    expect(await screen.findByText('Could not load bids.')).toBeInTheDocument();
    expect(screen.queryByText('Rajwada Caterers')).not.toBeInTheDocument();
  });
});
