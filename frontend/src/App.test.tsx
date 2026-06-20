import { render, screen } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { describe, expect, it, vi } from 'vitest';
import App from './App';

const chatResponse = {
  response: 'XV9',
  route: 'identity',
  avatar_state: 'idle',
  receipts: []
};

describe('XV9 app', () => {
  it('renders core panels and sends typed chat', async () => {
    globalThis.fetch = vi.fn(async (url, init) => {
      if (String(url).endsWith('/api/chat')) {
        expect(String(init?.body)).toContain("what's your name");
        return new Response(JSON.stringify(chatResponse), { status: 200 });
      }
      return new Response(JSON.stringify({ ok: true }), { status: 200 });
    }) as any;

    render(<App />);
    expect(screen.getByRole('heading', { name: 'XV9' })).toBeInTheDocument();
    expect(screen.getByLabelText('Avatar and voice')).toBeInTheDocument();
    expect(screen.getByText('Brain/Memory')).toBeInTheDocument();
    await userEvent.type(screen.getByPlaceholderText('Ask XV9...'), "what's your name");
    await userEvent.click(screen.getByLabelText('Send'));
    expect(await screen.findByText('identity')).toBeInTheDocument();
  });

  it('renders approval modal and reject prevents mutation', async () => {
    globalThis.fetch = vi.fn(async (url) => {
      if (String(url).endsWith('/api/chat')) {
        return new Response(JSON.stringify({
          response: 'Proposal created.',
          route: 'self_build_proposal',
          avatar_state: 'idle',
          receipts: [],
          approval: {
            id: 'approval-1',
            operation: 'self-build smoke apply',
            target: 'runtime/self_build_smoke/approved_apply_proof.md',
            files_affected: ['runtime/self_build_smoke/approved_apply_proof.md'],
            risk_level: 'low',
            destructive: false,
            local_mutation: true,
            external_mutation: false,
            command_or_action_preview: 'append note',
            rollback_plan: 'remove note',
            status: 'pending',
            created_at: 'now'
          }
        }), { status: 200 });
      }
      return new Response(JSON.stringify({ ok: true }), { status: 200 });
    }) as any;
    render(<App />);
    await userEvent.type(screen.getByPlaceholderText('Ask XV9...'), 'create a self-build proposal');
    await userEvent.click(screen.getByLabelText('Send'));
    expect(await screen.findByRole('dialog', { name: 'Approval required' })).toBeInTheDocument();
    await userEvent.click(screen.getByText('Reject'));
    expect(await screen.findByText('Rejected. No mutation was executed.')).toBeInTheDocument();
  });
});
