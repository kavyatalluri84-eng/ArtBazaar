import Cookies from 'js-cookie'
export const BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000'
const ACCESS = 'jwt_token'
const REFRESH = 'refresh_token'
export const getAccessToken = () => Cookies.get(ACCESS)
export const getRefreshToken = () => Cookies.get(REFRESH)
export const saveTokens = ({access, refresh}) => {
  Cookies.set(ACCESS, access, {expires: 1, sameSite: 'Lax'})
  Cookies.set(REFRESH, refresh, {expires: 7, sameSite: 'Lax'})
}
export const clearTokens = () => { Cookies.remove(ACCESS); Cookies.remove(REFRESH) }
export async function apiFetch(path, options = {}) {
  const headers = {...(options.headers || {})}
  if (!(options.body instanceof FormData)) headers['Content-Type'] = 'application/json'
  const token = getAccessToken()
  if (token) headers.Authorization = `Bearer ${token}`
  const response = await fetch(`${BASE_URL}${path}`, {...options, headers})
  if (response.status === 204 || response.status === 205) return null
  const data = await response.json().catch(() => ({}))
  if (!response.ok) {
    const first = Object.values(data)[0]
    throw new Error(typeof first === 'string' ? first : Array.isArray(first) ? first[0] : data.detail || 'Something went wrong')
  }
  return data
}
export const getErrorMessage = error => error?.message || 'Something went wrong'
