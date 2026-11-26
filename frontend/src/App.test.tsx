import { cleanup, render, screen } from '@testing-library/react';
import { afterEach, describe, expect, it, vi } from 'vitest';
import App from './App';

afterEach(() => {
  cleanup();
  vi.unstubAllEnvs();
});

describe('foundation page', () => {
  it('shows the product name and accurately describes availability', () => {
    vi.stubEnv('VITE_APP_TITLE', '');
    render(<App />);

    expect(screen.getByRole('heading', { level: 1 }).textContent).toBe(
      'AI Security & Trust Platform',
    );
    expect(screen.getByText(/Security advice and chat are not yet available/)).toBeTruthy();
    expect(screen.queryByRole('textbox')).toBeNull();
  });

  it('renders the configured title as text', () => {
    vi.stubEnv('VITE_APP_TITLE', '<script>alert("test")</script>');
    const { container } = render(<App />);

    expect(screen.getByRole('heading', { level: 1 }).textContent).toBe(
      '<script>alert("test")</script>',
    );
    expect(container.querySelector('script')).toBeNull();
  });
});
