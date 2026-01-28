import React from 'react';

interface AuthContextType {
  signIn: (token: string) => Promise<void>;
  signOut: () => Promise<void>;
  getToken: () => Promise<string | null>;
}

export const AuthContext = React.createContext<AuthContextType>({
  signIn: async () => {},
  signOut: async () => {},
  getToken: async () => null,
});

