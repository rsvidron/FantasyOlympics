import React, { createContext, useContext, useState, useEffect, ReactNode } from 'react';
import { User, AuthState } from '../types';
import { API_ENDPOINTS } from '../config/api';

interface AuthContextType extends AuthState {
  login: (email: string, password: string) => Promise<boolean>;
  register: (email: string, password: string, name: string) => Promise<boolean>;
  loginWithYahoo: () => Promise<void>;
  handleOAuthCallback: (token: string) => Promise<boolean>;
  logout: () => void;
}

const AuthContext = createContext<AuthContextType | undefined>(undefined);

export const useAuth = () => {
  const context = useContext(AuthContext);
  if (context === undefined) {
    throw new Error('useAuth must be used within an AuthProvider');
  }
  return context;
};

interface AuthProviderProps {
  children: ReactNode;
}

export const AuthProvider: React.FC<AuthProviderProps> = ({ children }) => {
  const [authState, setAuthState] = useState<AuthState>({
    user: null,
    token: null,
    loading: true,
  });

  useEffect(() => {
    // Check for stored auth token on app load
    const token = localStorage.getItem('fantasy_olympics_token');
    if (token) {
      // Verify token and get user info
      fetchUserInfo(token);
    } else {
      setAuthState(prev => ({ ...prev, loading: false }));
    }
  }, []);

  const fetchUserInfo = async (token: string) => {
    try {
      const response = await fetch(API_ENDPOINTS.USER_ME, {
        headers: {
          'Authorization': `Bearer ${token}`,
        },
      });

      if (response.ok) {
        const user = await response.json();
        setAuthState({
          user,
          token,
          loading: false,
        });
      } else {
        localStorage.removeItem('fantasy_olympics_token');
        setAuthState({
          user: null,
          token: null,
          loading: false,
        });
      }
    } catch (error) {
      localStorage.removeItem('fantasy_olympics_token');
      setAuthState({
        user: null,
        token: null,
        loading: false,
      });
    }
  };

  const login = async (email: string, password: string): Promise<boolean> => {
    try {
      const response = await fetch(API_ENDPOINTS.LOGIN, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({ email, password }),
      });

      if (response.ok) {
        const data = await response.json();
        localStorage.setItem('fantasy_olympics_token', data.token);
        setAuthState({
          user: data.user,
          token: data.token,
          loading: false,
        });
        return true;
      }
      return false;
    } catch (error) {
      return false;
    }
  };

  const register = async (email: string, password: string, name: string): Promise<boolean> => {
    try {
      const response = await fetch(API_ENDPOINTS.REGISTER, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({ email, password, name }),
      });

      if (response.ok) {
        const data = await response.json();
        localStorage.setItem('fantasy_olympics_token', data.token);
        setAuthState({
          user: data.user,
          token: data.token,
          loading: false,
        });
        return true;
      }
      return false;
    } catch (error) {
      return false;
    }
  };

  const loginWithYahoo = async (): Promise<void> => {
    try {
      const response = await fetch(API_ENDPOINTS.YAHOO_OAUTH_START);
      if (response.ok) {
        const data = await response.json();
        // Store state for validation
        localStorage.setItem('oauth_state', data.state);
        // Redirect to Yahoo OAuth
        window.location.href = data.authorization_url;
      } else {
        throw new Error('Failed to start Yahoo OAuth');
      }
    } catch (error) {
      console.error('Yahoo OAuth error:', error);
      throw error;
    }
  };

  const handleOAuthCallback = async (token: string): Promise<boolean> => {
    try {
      // Clean up OAuth state
      localStorage.removeItem('oauth_state');
      
      // Store the token and fetch user info
      localStorage.setItem('fantasy_olympics_token', token);
      await fetchUserInfo(token);
      return true;
    } catch (error) {
      console.error('OAuth callback error:', error);
      return false;
    }
  };

  const logout = () => {
    localStorage.removeItem('fantasy_olympics_token');
    localStorage.removeItem('oauth_state');
    setAuthState({
      user: null,
      token: null,
      loading: false,
    });
  };

  return (
    <AuthContext.Provider
      value={{
        ...authState,
        login,
        register,
        loginWithYahoo,
        handleOAuthCallback,
        logout,
      }}
    >
      {children}
    </AuthContext.Provider>
  );
};