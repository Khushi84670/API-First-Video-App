import React, { useEffect, useState } from 'react';
import { NavigationContainer } from '@react-navigation/native';
import { createStackNavigator } from '@react-navigation/stack';
import AsyncStorage from '@react-native-async-storage/async-storage';
import SignupScreen from './src/screens/SignupScreen';
import LoginScreen from './src/screens/LoginScreen';
import DashboardScreen from './src/screens/DashboardScreen';
import VideoPlayerScreen from './src/screens/VideoPlayerScreen';
import SettingsScreen from './src/screens/SettingsScreen';
import { AuthContext } from './src/context/AuthContext';

const Stack = createStackNavigator();

const App = () => {
  const [isLoading, setIsLoading] = useState(true);
  const [userToken, setUserToken] = useState<string | null>(null);

  useEffect(() => {
    // Check for stored token
    const checkToken = async () => {
      try {
        const token = await AsyncStorage.getItem('access_token');
        setUserToken(token);
      } catch (e) {
        console.error('Error loading token:', e);
      } finally {
        setIsLoading(false);
      }
    };

    checkToken();
  }, []);

  const authContext = {
    signIn: async (token: string) => {
      try {
        await AsyncStorage.setItem('access_token', token);
        setUserToken(token);
      } catch (e) {
        console.error('Error saving token:', e);
      }
    },
    signOut: async () => {
      try {
        await AsyncStorage.removeItem('access_token');
        await AsyncStorage.removeItem('refresh_token');
        setUserToken(null);
      } catch (e) {
        console.error('Error removing token:', e);
      }
    },
    getToken: async () => {
      try {
        return await AsyncStorage.getItem('access_token');
      } catch (e) {
        return null;
      }
    },
  };

  if (isLoading) {
    return null; // Or a loading screen
  }

  return (
    <AuthContext.Provider value={authContext}>
      <NavigationContainer>
        <Stack.Navigator screenOptions={{ headerShown: false }}>
          {userToken == null ? (
            <>
              <Stack.Screen name="Login" component={LoginScreen} />
              <Stack.Screen name="Signup" component={SignupScreen} />
            </>
          ) : (
            <>
              <Stack.Screen name="Dashboard" component={DashboardScreen} />
              <Stack.Screen name="VideoPlayer" component={VideoPlayerScreen} />
              <Stack.Screen name="Settings" component={SettingsScreen} />
            </>
          )}
        </Stack.Navigator>
      </NavigationContainer>
    </AuthContext.Provider>
  );
};

export default App;

