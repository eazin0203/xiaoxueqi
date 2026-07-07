const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || '/api'

export async function request(path, options = {}) {
  const response = await fetch(`${API_BASE_URL}${path}`, {
    headers: {
      'Content-Type': 'application/json',
      ...options.headers
    },
    ...options,
    body: options.body ? JSON.stringify(options.body) : undefined
  })

  if (!response.ok) {
    throw new Error(`HTTP ${response.status}: ${path}`)
  }

  if (response.status === 204) {
    return null
  }

  return response.json()
}
