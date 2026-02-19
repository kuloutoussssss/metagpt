import { useState, useEffect } from 'react'
import axios from 'axios'

export function useAuth() {
  const [isLoggedIn, setIsLoggedIn] = useState(false)
  const [username, setUsername] = useState(null)

  useEffect(() => {
    const handleAuthExpired = () => {
      setIsLoggedIn(false)
      setUsername(null)
    }

    window.addEventListener('auth-expired', handleAuthExpired)
    return () => {
      window.removeEventListener('auth-expired', handleAuthExpired)
    }
  }, [])

  const handleLogin = (username, token) => {
    setIsLoggedIn(true)
    setUsername(username)
  }

  const handleLogout = () => {
    localStorage.removeItem('auth_token')
    localStorage.removeItem('username')
    setIsLoggedIn(false)
    setUsername(null)
    delete axios.defaults.headers.common['Authorization']
  }

  return {
    isLoggedIn,
    username,
    handleLogin,
    handleLogout
  }
}
