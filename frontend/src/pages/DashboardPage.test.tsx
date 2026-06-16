import { render, screen, fireEvent, waitFor } from '@testing-library/react'
import { Subject } from 'rxjs'
import { afterEach, describe, expect, it, vi } from 'vitest'

const predictionSubject = new Subject<{
  status: 'idle' | 'loading' | 'success' | 'error'
  response?: {
    home_win_prob: number
    draw_prob: number
    away_win_prob: number
    model_version: string
  }
} >()

vi.mock('../state/matches.store', async () => {
  const actual = await vi.importActual<typeof import('../state/matches.store')>('../state/matches.store')
  return {
    ...actual,
    predictions$: predictionSubject.asObservable(),
    requestPrediction: vi.fn(async () => {
      predictionSubject.next({
        status: 'success',
        response: {
          home_win_prob: 0.6,
          draw_prob: 0.2,
          away_win_prob: 0.2,
          model_version: 'test-version',
        },
      })
    }),
  }
})

vi.mock('../api/client', () => ({
  fetchHealth: vi.fn().mockResolvedValue({ status: 'ok' }),
}))

describe('DashboardPage', () => {
  afterEach(() => {
    vi.clearAllMocks()
  })

  it('renders prediction results after submitting the form', async () => {
    const { DashboardPage } = await import('./DashboardPage')
    render(<DashboardPage />)

    fireEvent.click(screen.getByRole('button', { name: /predict match/i }))

    await waitFor(() => {
      expect(screen.getByText('60%')).toBeInTheDocument()
      expect(screen.getAllByText('test-version').length).toBeGreaterThanOrEqual(1)
    })
  })
})
