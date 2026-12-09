function errorMessage(body) {
  if (!body) return 'Something went wrong'
  if (typeof body.detail === 'string') return body.detail
  if (body.error === 'validation_error' && Array.isArray(body.details)) {
    return body.details.map(d => d.msg).join(', ')
  }
  return 'Something went wrong'
}

export async function api(path, method = 'GET', data = null) {
  const options = { method, headers: {} }
  if (data) {
    options.headers['Content-Type'] = 'application/json'
    options.body = JSON.stringify(data)
  }
  const res = await fetch('/api/v1' + path, options)
  let body = null
  try {
    body = await res.json()
  } catch (e) {
    body = null
  }
  return { ok: res.ok, status: res.status, body, error: res.ok ? null : errorMessage(body) }
}