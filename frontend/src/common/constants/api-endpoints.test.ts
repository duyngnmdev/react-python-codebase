import { describe, expect, it } from 'vitest'

import { API_ENDPOINTS } from './api-endpoints'

describe('API_ENDPOINTS', () => {
  it('uses /api/v1 for health', () => {
    expect(API_ENDPOINTS.HEALTH).toContain('/api/v1/health')
  })

  it('uses /api/v1 for llm generate', () => {
    expect(API_ENDPOINTS.LLM_GENERATE).toContain('/api/v1/llm/generate')
  })
})
