"""Mobile Application Generator

This module provides functionality to generate mobile applications
using React Native and Expo frameworks.
"""

import os
import json
from typing import Dict, List, Optional, Any
from dataclasses import dataclass
import logging
from pathlib import Path

from .interfaces import (
    ICodeGenerator, CodeGenerationRequest, CodeGenerationResult,
    Language, ProjectType
)
from .config import ConfigurationManager

@dataclass
class MobileFramework:
    """Represents a mobile application framework."""
    name: str
    language: str
    dependencies: List[str]
    templates: Dict[str, str]
    build_config: Dict[str, Any]

class MobileApplicationGenerator(ICodeGenerator):
    """Generator for mobile applications using React Native and Expo."""
    
    def __init__(self, config_manager: Optional[ConfigurationManager] = None):
        """Initialize the mobile application generator."""
        self.config_manager = config_manager or ConfigurationManager()
        self.frameworks = self._initialize_frameworks()
        self.supported_frameworks = {name: framework for name, framework in self.frameworks.items()}
        self.logger = logging.getLogger(__name__)
    
    def _initialize_frameworks(self) -> Dict[str, MobileFramework]:
        """Initialize supported mobile frameworks."""
        return {
            'react-native': MobileFramework(
                name='React Native',
                language='JavaScript',
                dependencies=[
                    'react-native',
                    'react',
                    '@react-navigation/native',
                    '@react-navigation/stack',
                    'react-native-screens',
                    'react-native-safe-area-context'
                ],
                templates=self._get_react_native_templates(),
                build_config={
                    'type': 'react-native',
                    'entry_point': 'index.js',
                    'ios_entry': 'ios/main.m',
                    'android_entry': 'android/app/src/main/java/com/app/MainActivity.java'
                }
            ),
            'expo': MobileFramework(
                name='Expo',
                language='JavaScript',
                dependencies=[
                    'expo',
                    'react-native',
                    'react',
                    '@expo/vector-icons',
                    'expo-status-bar',
                    'expo-notifications',
                    'expo-location',
                    'expo-camera',
                    'expo-media-library',
                    'expo-permissions',
                    '@react-navigation/native',
                    '@react-navigation/stack',
                    '@react-navigation/bottom-tabs',
                    'react-native-screens',
                    'react-native-safe-area-context',
                    '@reduxjs/toolkit',
                    'react-redux'
                ],
                templates=self._get_expo_templates(),
                build_config={
                    'type': 'expo',
                    'entry_point': 'App.js',
                    'config_file': 'app.json'
                }
            )
        }
    
    def generate_code(self, request: CodeGenerationRequest) -> CodeGenerationResult:
        """Generate mobile application code based on the request."""

        try:
            # Get context data
            context = request.context or {}
            requirements = context.get('requirements', [])
            
            # Detect framework from requirements or description
            framework_name = None
            if isinstance(requirements, list) and requirements:
                # Try to find framework in requirements list
                for req in requirements:
                    if isinstance(req, str) and req.lower() in [f.lower() for f in self.frameworks.keys()]:
                        # Find the actual framework name with correct case
                        for fw_name in self.frameworks.keys():
                            if fw_name.lower() == req.lower():
                                framework_name = fw_name
                                break
                        break
            
            # If no framework found in requirements, try to detect from prompt
            if not framework_name:
                prompt_lower = request.prompt.lower()
                if 'expo' in prompt_lower:
                    framework_name = 'expo'
                elif 'react native' in prompt_lower or 'react-native' in prompt_lower:
                    framework_name = 'react-native'
                else:
                    # Default to Expo for easier setup
                    framework_name = 'expo'
            
            if framework_name not in self.frameworks:
                return CodeGenerationResult(
                    success=False,
                    error_message=f"Unsupported mobile framework: {framework_name}",
                    code="",
                    files={},
                    metadata={}
                )
            
            framework = self.frameworks[framework_name]
            
            # Generate project structure
            files = {}
            
            # Add framework-specific templates
            for filename, template in framework.templates.items():
                files[filename] = template
            
            # Add package.json with dependencies
            files['package.json'] = self._generate_package_json(framework, request)
            
            # Add README with setup instructions
            app_name = request.context.get('app_name', 'mobile-app') if request.context else 'mobile-app'
            files['README.md'] = self._generate_readme(framework, app_name)
            
            return CodeGenerationResult(
                success=True,
                code=f"Successfully generated {framework.name} mobile application",
                files=files,
                metadata={
                    'framework': framework.name,
                    'language': framework.language,
                    'entry_point': framework.build_config.get('entry_point'),
                    'dependencies': framework.dependencies
                }
            )
            
        except Exception as e:
            self.logger.error(f"Error generating mobile application: {str(e)}")
            return CodeGenerationResult(
                success=False,
                error_message=str(e),
                code="",
                files={},
                metadata={}
            )
    
    def _generate_project_files(self, framework: MobileFramework, request: CodeGenerationRequest) -> Dict[str, str]:
        """Generate the main project files."""
        files = {}
        
        # Add framework-specific templates
        for filename, template in framework.templates.items():
            files[filename] = template
        
        return files
    
    def _generate_package_json(self, framework: MobileFramework, request: CodeGenerationRequest) -> str:
        """Generate package.json file."""
        app_name = request.context.get('app_name', 'mobile-app') if request.context else 'mobile-app'
        
        if framework.name == 'Expo':
            package_data = {
                "name": app_name,
                "version": "1.0.0",
                "main": "node_modules/expo/AppEntry.js",
                "scripts": {
                    "start": "expo start",
                    "android": "expo start --android",
                    "ios": "expo start --ios",
                    "web": "expo start --web",
                    "eject": "expo eject"
                },
                "dependencies": {
                    "expo": "~49.0.0",
                    "react": "18.2.0",
                    "react-native": "0.72.6",
                    "@expo/vector-icons": "^13.0.0",
                    "expo-status-bar": "~1.6.0",
                    "@react-navigation/native": "^6.0.0",
                    "@react-navigation/stack": "^6.0.0",
                    "react-native-screens": "~3.22.0",
                    "react-native-safe-area-context": "4.6.3"
                },
                "devDependencies": {
                    "@babel/core": "^7.20.0"
                },
                "private": True
            }
        else:  # React Native
            package_data = {
                "name": app_name,
                "version": "0.0.1",
                "private": True,
                "scripts": {
                    "android": "react-native run-android",
                    "ios": "react-native run-ios",
                    "start": "react-native start",
                    "test": "jest",
                    "lint": "eslint ."
                },
                "dependencies": {
                    "react": "18.2.0",
                    "react-native": "0.72.6",
                    "@react-navigation/native": "^6.1.9",
                    "@react-navigation/stack": "^6.3.20",
                    "@react-navigation/bottom-tabs": "^6.5.11",
                    "react-native-screens": "^3.25.0",
                    "react-native-safe-area-context": "^4.7.4",
                    "react-native-vector-icons": "^10.0.3",
                    "@reduxjs/toolkit": "^1.9.7",
                    "react-redux": "^8.1.3",
                    "react-native-permissions": "^3.10.1",
                    "react-native-push-notification": "^8.1.1"
                },
                "devDependencies": {
                    "@babel/core": "^7.20.0",
                    "@babel/preset-env": "^7.20.0",
                    "@babel/runtime": "^7.20.0",
                    "@react-native/eslint-config": "^0.72.0",
                    "@react-native/metro-config": "^0.72.0",
                    "@tsconfig/react-native": "^3.0.0",
                    "@types/react": "^18.0.24",
                    "@types/react-test-renderer": "^18.0.0",
                    "babel-jest": "^29.2.1",
                    "eslint": "^8.19.0",
                    "jest": "^29.2.1",
                    "metro-react-native-babel-preset": "0.76.8",
                    "prettier": "^2.4.1",
                    "react-test-renderer": "18.2.0",
                    "typescript": "4.8.4"
                },
                "jest": {
                    "preset": "react-native"
                }
            }
        
        return json.dumps(package_data, indent=2)
    
    def _generate_readme(self, framework: MobileFramework, app_name: str) -> str:
        """Generate README.md file."""
        if not app_name:
            app_name = 'Mobile App'
        
        if framework.name == 'Expo':
            return f"""# {app_name}

A mobile application built with Expo and React Native.

## Getting Started

### Prerequisites

- Node.js (version 16 or later)
- npm or yarn
- Expo CLI: `npm install -g @expo/cli`
- Expo Go app on your mobile device (for testing)

### Installation

1. Install dependencies:
   ```bash
   npm install
   ```

2. Start the development server:
   ```bash
   npm start
   ```

3. Scan the QR code with Expo Go app to run on your device

### Available Scripts

- `npm start` - Start the Expo development server
- `npm run android` - Run on Android device/emulator
- `npm run ios` - Run on iOS device/simulator
- `npm run web` - Run in web browser

### Building for Production

1. Build for Android:
   ```bash
   expo build:android
   ```

2. Build for iOS:
   ```bash
   expo build:ios
   ```

### Project Structure

```
{app_name}/
├── App.js              # Main application component
├── app.json           # Expo configuration
├── package.json       # Dependencies and scripts
├── components/        # Reusable components
├── screens/          # Screen components
├── navigation/       # Navigation configuration
└── assets/          # Images, fonts, etc.
```

## Learn More

- [Expo Documentation](https://docs.expo.dev/)
- [React Native Documentation](https://reactnative.dev/docs/getting-started)
"""
        else:  # React Native
            return f"""# {app_name}

A mobile application built with React Native.

## Getting Started

### Prerequisites

- Node.js (version 16 or later)
- npm or yarn
- React Native CLI: `npm install -g react-native-cli`
- Android Studio (for Android development)
- Xcode (for iOS development, macOS only)

### Installation

1. Install dependencies:
   ```bash
   npm install
   ```

2. For iOS (macOS only):
   ```bash
   cd ios && pod install && cd ..
   ```

3. Start the Metro bundler:
   ```bash
   npm start
   ```

4. Run on device/emulator:
   ```bash
   # Android
   npm run android
   
   # iOS (macOS only)
   npm run ios
   ```

### Available Scripts

- `npm start` - Start the Metro bundler
- `npm run android` - Run on Android device/emulator
- `npm run ios` - Run on iOS device/simulator
- `npm test` - Run tests
- `npm run lint` - Run ESLint

### Project Structure

```
{app_name}/
├── index.js           # Entry point
├── App.js            # Main application component
├── package.json      # Dependencies and scripts
├── android/         # Android-specific code
├── ios/            # iOS-specific code
├── components/     # Reusable components
├── screens/       # Screen components
└── navigation/    # Navigation configuration
```

## Learn More

- [React Native Documentation](https://reactnative.dev/docs/getting-started)
- [React Navigation](https://reactnavigation.org/)
"""
    
    def _get_expo_templates(self) -> Dict[str, str]:
        """Get Expo application templates."""
        return {
            'App.js': '''import React from 'react';
import { Provider } from 'react-redux';
import { store } from './store/store';
import AppNavigator from './navigation/AppNavigator';

function App() {
  return (
    <Provider store={store}>
      <AppNavigator />
    </Provider>
  );
}

export default App;''',
            'app.json': '''{
  "expo": {
    "name": "mobile-app",
    "slug": "mobile-app",
    "version": "1.0.0",
    "orientation": "portrait",
    "icon": "./assets/icon.png",
    "userInterfaceStyle": "light",
    "splash": {
      "image": "./assets/splash.png",
      "resizeMode": "contain",
      "backgroundColor": "#ffffff"
    },
    "assetBundlePatterns": [
      "**/*"
    ],
    "ios": {
      "supportsTablet": true
    },
    "android": {
      "adaptiveIcon": {
        "foregroundImage": "./assets/adaptive-icon.png",
        "backgroundColor": "#FFFFFF"
      }
    },
    "web": {
      "favicon": "./assets/favicon.png"
    }
  }
}''',
            'babel.config.js': '''module.exports = function(api) {
  api.cache(true);
  return {
    presets: ['babel-preset-expo'],
  };
};''',
            'components/Button.js': '''import React from 'react';
import { TouchableOpacity, Text, StyleSheet } from 'react-native';

const Button = ({ title, onPress, style, textStyle }) => {
  return (
    <TouchableOpacity style={[styles.button, style]} onPress={onPress}>
      <Text style={[styles.buttonText, textStyle]}>{title}</Text>
    </TouchableOpacity>
  );
};

const styles = StyleSheet.create({
  button: {
    backgroundColor: '#007AFF',
    paddingHorizontal: 20,
    paddingVertical: 12,
    borderRadius: 8,
    alignItems: 'center',
    justifyContent: 'center',
  },
  buttonText: {
    color: '#FFFFFF',
    fontSize: 16,
    fontWeight: '600',
  },
});

export default Button;''',
            'components/NotificationManager.js': '''import { Alert, Platform } from 'react-native';
import * as Notifications from 'expo-notifications';

class NotificationManager {
  static async requestPermissions() {
    if (Platform.OS === 'android') {
      await Notifications.setNotificationChannelAsync('default', {
        name: 'default',
        importance: Notifications.AndroidImportance.MAX,
        vibrationPattern: [0, 250, 250, 250],
        lightColor: '#FF231F7C',
      });
    }

    const { status: existingStatus } = await Notifications.getPermissionsAsync();
    let finalStatus = existingStatus;
    
    if (existingStatus !== 'granted') {
      const { status } = await Notifications.requestPermissionsAsync();
      finalStatus = status;
    }
    
    if (finalStatus !== 'granted') {
      Alert.alert('Permission required', 'Push notifications permission is required for this app to work properly.');
      return false;
    }
    
    return true;
  }

  static async scheduleNotification(title, body, trigger = null) {
    await Notifications.scheduleNotificationAsync({
      content: {
        title,
        body,
        data: { data: 'goes here' },
      },
      trigger: trigger || { seconds: 2 },
    });
  }

  static async cancelAllNotifications() {
    await Notifications.cancelAllScheduledNotificationsAsync();
  }
}

export default NotificationManager;''',
            'components/PermissionManager.js': '''import { Alert, Linking, Platform } from 'react-native';
import * as Location from 'expo-location';
import * as Camera from 'expo-camera';
import * as MediaLibrary from 'expo-media-library';

class PermissionManager {
  static async requestLocationPermission() {
    try {
      const { status } = await Location.requestForegroundPermissionsAsync();
      if (status !== 'granted') {
        Alert.alert(
          'Permission Denied',
          'Location permission is required for this feature.',
          [
            { text: 'Cancel', style: 'cancel' },
            { text: 'Settings', onPress: () => Linking.openSettings() }
          ]
        );
        return false;
      }
      return true;
    } catch (error) {
      console.error('Error requesting location permission:', error);
      return false;
    }
  }

  static async requestCameraPermission() {
    try {
      const { status } = await Camera.requestCameraPermissionsAsync();
      if (status !== 'granted') {
        Alert.alert(
          'Permission Denied',
          'Camera permission is required for this feature.',
          [
            { text: 'Cancel', style: 'cancel' },
            { text: 'Settings', onPress: () => Linking.openSettings() }
          ]
        );
        return false;
      }
      return true;
    } catch (error) {
      console.error('Error requesting camera permission:', error);
      return false;
    }
  }

  static async requestMediaLibraryPermission() {
    try {
      const { status } = await MediaLibrary.requestPermissionsAsync();
      if (status !== 'granted') {
        Alert.alert(
          'Permission Denied',
          'Media library permission is required for this feature.',
          [
            { text: 'Cancel', style: 'cancel' },
            { text: 'Settings', onPress: () => Linking.openSettings() }
          ]
        );
        return false;
      }
      return true;
    } catch (error) {
      console.error('Error requesting media library permission:', error);
      return false;
    }
  }
}

export default PermissionManager;''',
            'screens/HomeScreen.js': '''import React from 'react';
import { View, Text, StyleSheet, SafeAreaView } from 'react-native';
import { useSelector, useDispatch } from 'react-redux';
import Button from '../components/Button';
import { setProfile } from '../store/userSlice';

const HomeScreen = ({ navigation }) => {
  const dispatch = useDispatch();
  const user = useSelector((state) => state.user);
  const settings = useSelector((state) => state.settings);

  const handleGetStarted = () => {
    // Example of updating Redux state
    dispatch(setProfile({ name: 'New User' }));
    console.log('Button pressed! User state updated.');
  };

  return (
    <SafeAreaView style={[styles.container, settings.theme === 'dark' && styles.darkContainer]}>
      <View style={styles.content}>
        <Text style={[styles.title, settings.theme === 'dark' && styles.darkText]}>Home Screen</Text>
        <Text style={[styles.subtitle, settings.theme === 'dark' && styles.darkSubtitle]}>
          Welcome to your mobile app{user.profile.name ? `, ${user.profile.name}` : ''}!
        </Text>
        
        <Button
          title="Get Started"
          onPress={handleGetStarted}
          style={styles.button}
        />
        
        <View style={styles.statusContainer}>
          <Text style={[styles.statusText, settings.theme === 'dark' && styles.darkText]}>
            Theme: {settings.theme}
          </Text>
          <Text style={[styles.statusText, settings.theme === 'dark' && styles.darkText]}>
            Notifications: {settings.notifications.push ? 'Enabled' : 'Disabled'}
          </Text>
        </View>
      </View>
    </SafeAreaView>
  );
};

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: '#fff',
  },
  darkContainer: {
    backgroundColor: '#1a1a1a',
  },
  content: {
    flex: 1,
    justifyContent: 'center',
    alignItems: 'center',
    padding: 20,
  },
  title: {
    fontSize: 28,
    fontWeight: 'bold',
    marginBottom: 10,
    color: '#333',
  },
  darkText: {
    color: '#fff',
  },
  subtitle: {
    fontSize: 16,
    marginBottom: 30,
    color: '#666',
    textAlign: 'center',
  },
  darkSubtitle: {
    color: '#ccc',
  },
  button: {
    marginTop: 20,
  },
  statusContainer: {
    marginTop: 40,
    padding: 15,
    backgroundColor: '#f8f9fa',
    borderRadius: 8,
    width: '100%',
  },
  statusText: {
    fontSize: 14,
    color: '#666',
    marginBottom: 5,
  },
});

export default HomeScreen;''',
            'navigation/AppNavigator.js': '''import React from 'react';
import { NavigationContainer } from '@react-navigation/native';
import { createStackNavigator } from '@react-navigation/stack';
import { createBottomTabNavigator } from '@react-navigation/bottom-tabs';
import { Ionicons } from '@expo/vector-icons';
import { StyleSheet, Text, View, SafeAreaView, ScrollView } from 'react-native';
import { StatusBar } from 'expo-status-bar';

import HomeScreen from '../screens/HomeScreen';
import ProfileScreen from '../screens/ProfileScreen';
import SettingsScreen from '../screens/SettingsScreen';

const Stack = createStackNavigator();
const Tab = createBottomTabNavigator();

function WelcomeScreen() {
  return (
    <SafeAreaView style={styles.container}>
      <ScrollView contentInsetAdjustmentBehavior="automatic">
        <View style={styles.content}>
          <Text style={styles.title}>Welcome to Your Mobile App!</Text>
          <Text style={styles.subtitle}>Built with Expo and React Native</Text>
          
          <View style={styles.section}>
            <Text style={styles.sectionTitle}>Getting Started</Text>
            <Text style={styles.sectionText}>
              Edit App.js to change this screen and then come back to see your edits.
            </Text>
          </View>
          
          <View style={styles.section}>
            <Text style={styles.sectionTitle}>Features</Text>
            <Text style={styles.sectionText}>
              • Cross-platform development{"\n"}
              • Hot reloading{"\n"}
              • Native performance{"\n"}
              • Rich ecosystem
            </Text>
          </View>
        </View>
      </ScrollView>
      <StatusBar style="auto" />
    </SafeAreaView>
  );
}

function TabNavigator() {
  return (
    <Tab.Navigator
      screenOptions={({ route }) => ({
        tabBarIcon: ({ focused, color, size }) => {
          let iconName;

          if (route.name === 'Home') {
            iconName = focused ? 'home' : 'home-outline';
          } else if (route.name === 'Profile') {
            iconName = focused ? 'person' : 'person-outline';
          } else if (route.name === 'Settings') {
            iconName = focused ? 'settings' : 'settings-outline';
          }

          return <Ionicons name={iconName} size={size} color={color} />;
        },
        tabBarActiveTintColor: '#007AFF',
        tabBarInactiveTintColor: 'gray',
      })}
    >
      <Tab.Screen name="Home" component={HomeScreen} />
      <Tab.Screen name="Profile" component={ProfileScreen} />
      <Tab.Screen name="Settings" component={SettingsScreen} />
    </Tab.Navigator>
  );
}

export default function AppNavigator() {
  return (
    <NavigationContainer>
      <Stack.Navigator initialRouteName="Welcome">
        <Stack.Screen 
          name="Welcome" 
          component={WelcomeScreen} 
          options={{ title: 'Mobile App' }}
        />
        <Stack.Screen 
          name="Main" 
          component={TabNavigator} 
          options={{ headerShown: false }}
        />
      </Stack.Navigator>
    </NavigationContainer>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: '#fff',
  },
  content: {
    padding: 20,
  },
  title: {
    fontSize: 28,
    fontWeight: 'bold',
    textAlign: 'center',
    marginBottom: 10,
    color: '#333',
  },
  subtitle: {
    fontSize: 16,
    textAlign: 'center',
    marginBottom: 30,
    color: '#666',
  },
  section: {
    marginBottom: 25,
    padding: 15,
    backgroundColor: '#f8f9fa',
    borderRadius: 8,
  },
  sectionTitle: {
    fontSize: 20,
    fontWeight: '600',
    marginBottom: 10,
    color: '#333',
  },
  sectionText: {
    fontSize: 16,
    lineHeight: 24,
    color: '#555',
  },
});''',
            'screens/ProfileScreen.js': '''import React, { useState, useEffect } from 'react';
import { View, Text, StyleSheet, SafeAreaView, Alert } from 'react-native';
import Button from '../components/Button';
import PermissionManager from '../components/PermissionManager';
import NotificationManager from '../components/NotificationManager';

const ProfileScreen = () => {
  const [hasLocationPermission, setHasLocationPermission] = useState(false);
  const [hasCameraPermission, setHasCameraPermission] = useState(false);

  useEffect(() => {
    checkPermissions();
  }, []);

  const checkPermissions = async () => {
    // Check permissions status on component mount
    // This is a simplified check - in a real app you'd want to check actual permission status
  };

  const requestLocationPermission = async () => {
    const granted = await PermissionManager.requestLocationPermission();
    setHasLocationPermission(granted);
    if (granted) {
      Alert.alert('Success', 'Location permission granted!');
    }
  };

  const requestCameraPermission = async () => {
    const granted = await PermissionManager.requestCameraPermission();
    setHasCameraPermission(granted);
    if (granted) {
      Alert.alert('Success', 'Camera permission granted!');
    }
  };

  const sendTestNotification = async () => {
    const granted = await NotificationManager.requestPermissions();
    if (granted) {
      await NotificationManager.scheduleNotification(
        'Test Notification',
        'This is a test notification from your app!'
      );
      Alert.alert('Success', 'Test notification scheduled!');
    }
  };

  return (
    <SafeAreaView style={styles.container}>
      <View style={styles.content}>
        <Text style={styles.title}>Profile</Text>
        <Text style={styles.subtitle}>Manage your app permissions and settings</Text>
        
        <View style={styles.section}>
          <Text style={styles.sectionTitle}>Permissions</Text>
          
          <Button
            title="Request Location Permission"
            onPress={requestLocationPermission}
            style={[styles.button, hasLocationPermission && styles.buttonGranted]}
          />
          
          <Button
            title="Request Camera Permission"
            onPress={requestCameraPermission}
            style={[styles.button, hasCameraPermission && styles.buttonGranted]}
          />
        </View>
        
        <View style={styles.section}>
          <Text style={styles.sectionTitle}>Notifications</Text>
          
          <Button
            title="Send Test Notification"
            onPress={sendTestNotification}
            style={styles.button}
          />
        </View>
      </View>
    </SafeAreaView>
  );
};

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: '#fff',
  },
  content: {
    flex: 1,
    padding: 20,
  },
  title: {
    fontSize: 28,
    fontWeight: 'bold',
    marginBottom: 10,
    color: '#333',
    textAlign: 'center',
  },
  subtitle: {
    fontSize: 16,
    marginBottom: 30,
    color: '#666',
    textAlign: 'center',
  },
  section: {
    marginBottom: 30,
  },
  sectionTitle: {
    fontSize: 20,
    fontWeight: '600',
    marginBottom: 15,
    color: '#333',
  },
  button: {
    marginBottom: 10,
  },
  buttonGranted: {
    backgroundColor: '#28a745',
  },
});

export default ProfileScreen;''',
            'screens/SettingsScreen.js': '''import React from 'react';
import { View, Text, StyleSheet, SafeAreaView, Switch, Platform } from 'react-native';
import { useState } from 'react';

const SettingsScreen = () => {
  const [notificationsEnabled, setNotificationsEnabled] = useState(true);
  const [darkModeEnabled, setDarkModeEnabled] = useState(false);
  const [locationEnabled, setLocationEnabled] = useState(false);

  return (
    <SafeAreaView style={styles.container}>
      <View style={styles.content}>
        <Text style={styles.title}>Settings</Text>
        
        <View style={styles.settingItem}>
          <Text style={styles.settingLabel}>Enable Notifications</Text>
          <Switch
            value={notificationsEnabled}
            onValueChange={setNotificationsEnabled}
            trackColor={{ false: '#767577', true: '#81b0ff' }}
            thumbColor={notificationsEnabled ? '#007AFF' : '#f4f3f4'}
          />
        </View>
        
        <View style={styles.settingItem}>
          <Text style={styles.settingLabel}>Dark Mode</Text>
          <Switch
            value={darkModeEnabled}
            onValueChange={setDarkModeEnabled}
            trackColor={{ false: '#767577', true: '#81b0ff' }}
            thumbColor={darkModeEnabled ? '#007AFF' : '#f4f3f4'}
          />
        </View>
        
        <View style={styles.settingItem}>
          <Text style={styles.settingLabel}>Location Services</Text>
          <Switch
            value={locationEnabled}
            onValueChange={setLocationEnabled}
            trackColor={{ false: '#767577', true: '#81b0ff' }}
            thumbColor={locationEnabled ? '#007AFF' : '#f4f3f4'}
          />
        </View>
        
        <View style={styles.infoSection}>
          <Text style={styles.infoTitle}>App Information</Text>
          <Text style={styles.infoText}>Platform: {Platform.OS}</Text>
          <Text style={styles.infoText}>Version: 1.0.0</Text>
          <Text style={styles.infoText}>Build: {Platform.Version}</Text>
        </View>
      </View>
    </SafeAreaView>
  );
};

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: '#fff',
  },
  content: {
    flex: 1,
    padding: 20,
  },
  title: {
    fontSize: 28,
    fontWeight: 'bold',
    marginBottom: 30,
    color: '#333',
    textAlign: 'center',
  },
  settingItem: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    paddingVertical: 15,
    borderBottomWidth: 1,
    borderBottomColor: '#e0e0e0',
  },
  settingLabel: {
    fontSize: 16,
    color: '#333',
  },
  infoSection: {
    marginTop: 40,
    padding: 20,
    backgroundColor: '#f8f9fa',
    borderRadius: 8,
  },
  infoTitle: {
    fontSize: 18,
    fontWeight: '600',
    marginBottom: 10,
    color: '#333',
  },
  infoText: {
    fontSize: 14,
    color: '#666',
    marginBottom: 5,
  },
});

export default SettingsScreen;''',
            'store/store.js': '''import { configureStore } from '@reduxjs/toolkit';
import userReducer from './userSlice';
import settingsReducer from './settingsSlice';

export const store = configureStore({
  reducer: {
    user: userReducer,
    settings: settingsReducer,
  },
});

export type RootState = ReturnType<typeof store.getState>;
export type AppDispatch = typeof store.dispatch;''',
            'store/userSlice.js': '''import { createSlice } from '@reduxjs/toolkit';

const initialState = {
  profile: {
    name: '',
    email: '',
    avatar: null,
  },
  preferences: {
    notifications: true,
    darkMode: false,
    language: 'en',
  },
  isLoggedIn: false,
};

const userSlice = createSlice({
  name: 'user',
  initialState,
  reducers: {
    setProfile: (state, action) => {
      state.profile = { ...state.profile, ...action.payload };
    },
    setPreferences: (state, action) => {
      state.preferences = { ...state.preferences, ...action.payload };
    },
    setLoginStatus: (state, action) => {
      state.isLoggedIn = action.payload;
    },
    resetUser: (state) => {
      return initialState;
    },
  },
});

export const { setProfile, setPreferences, setLoginStatus, resetUser } = userSlice.actions;
export default userSlice.reducer;''',
            'store/settingsSlice.js': '''import { createSlice } from '@reduxjs/toolkit';

const initialState = {
  theme: 'light',
  language: 'en',
  notifications: {
    push: true,
    email: true,
    sms: false,
  },
  privacy: {
    location: false,
    analytics: true,
    crashReporting: true,
  },
};

const settingsSlice = createSlice({
  name: 'settings',
  initialState,
  reducers: {
    setTheme: (state, action) => {
      state.theme = action.payload;
    },
    setLanguage: (state, action) => {
      state.language = action.payload;
    },
    setNotificationSettings: (state, action) => {
      state.notifications = { ...state.notifications, ...action.payload };
    },
    setPrivacySettings: (state, action) => {
      state.privacy = { ...state.privacy, ...action.payload };
    },
    resetSettings: (state) => {
      return initialState;
    },
  },
});

export const {
  setTheme,
  setLanguage,
  setNotificationSettings,
  setPrivacySettings,
  resetSettings,
} = settingsSlice.actions;
export default settingsSlice.reducer;'''
        }
    
    def _get_react_native_templates(self) -> Dict[str, str]:
        """Get React Native application templates."""
        return {
            'index.js': '''import { AppRegistry } from 'react-native';
import App from './App';
import { name as appName } from './app.json';

AppRegistry.registerComponent(appName, () => App);''',
            'App.js': '''import React from 'react';
import { Provider } from 'react-redux';
import { store } from './store/store';
import AppNavigator from './navigation/AppNavigator';

function App() {
  return (
    <Provider store={store}>
      <AppNavigator />
    </Provider>
  );
}

export default App;''',
            'app.json': '''{
  "name": "MobileApp",
  "displayName": "Mobile App"
}''',
            'metro.config.js': '''const { getDefaultConfig, mergeConfig } = require('@react-native/metro-config');

/**
 * Metro configuration
 * https://facebook.github.io/metro/docs/configuration
 *
 * @type {import('metro-config').MetroConfig}
 */
const config = {};

module.exports = mergeConfig(getDefaultConfig(__dirname), config);''',
            'babel.config.js': '''module.exports = {
  presets: ['module:metro-react-native-babel-preset'],
};''',
            'components/Button.js': '''import React from 'react';
import { TouchableOpacity, Text, StyleSheet } from 'react-native';

const Button = ({ title, onPress, style, textStyle }) => {
  return (
    <TouchableOpacity style={[styles.button, style]} onPress={onPress}>
      <Text style={[styles.buttonText, textStyle]}>{title}</Text>
    </TouchableOpacity>
  );
};

const styles = StyleSheet.create({
  button: {
    backgroundColor: '#007AFF',
    paddingHorizontal: 20,
    paddingVertical: 12,
    borderRadius: 8,
    alignItems: 'center',
    justifyContent: 'center',
  },
  buttonText: {
    color: '#FFFFFF',
    fontSize: 16,
    fontWeight: '600',
  },
});

export default Button;''',
            'screens/HomeScreen.js': '''import React from 'react';
import { View, Text, StyleSheet, SafeAreaView } from 'react-native';
import { useSelector, useDispatch } from 'react-redux';
import Button from '../components/Button';
import { setProfile } from '../store/userSlice';

const HomeScreen = ({ navigation }) => {
  const dispatch = useDispatch();
  const user = useSelector((state) => state.user);
  const settings = useSelector((state) => state.settings);

  const handleGetStarted = () => {
    // Example of updating Redux state
    dispatch(setProfile({ name: 'New User' }));
    console.log('Button pressed! User state updated.');
  };

  return (
    <SafeAreaView style={[styles.container, settings.theme === 'dark' && styles.darkContainer]}>
      <View style={styles.content}>
        <Text style={[styles.title, settings.theme === 'dark' && styles.darkText]}>Home Screen</Text>
        <Text style={[styles.subtitle, settings.theme === 'dark' && styles.darkSubtitle]}>
          Welcome to React Native{user.profile.name ? `, ${user.profile.name}` : ''}!
        </Text>
        
        <Button
          title="Get Started"
          onPress={handleGetStarted}
          style={styles.button}
        />
        
        <View style={styles.statusContainer}>
          <Text style={[styles.statusText, settings.theme === 'dark' && styles.darkText]}>
            Theme: {settings.theme}
          </Text>
          <Text style={[styles.statusText, settings.theme === 'dark' && styles.darkText]}>
            Notifications: {settings.notifications.push ? 'Enabled' : 'Disabled'}
          </Text>
        </View>
      </View>
    </SafeAreaView>
  );
};

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: '#fff',
  },
  darkContainer: {
    backgroundColor: '#1a1a1a',
  },
  content: {
    flex: 1,
    justifyContent: 'center',
    alignItems: 'center',
    padding: 20,
  },
  title: {
    fontSize: 28,
    fontWeight: 'bold',
    marginBottom: 10,
    color: '#333',
  },
  darkText: {
    color: '#fff',
  },
  subtitle: {
    fontSize: 16,
    marginBottom: 30,
    color: '#666',
    textAlign: 'center',
  },
  darkSubtitle: {
    color: '#ccc',
  },
  button: {
    marginTop: 20,
  },
  statusContainer: {
    marginTop: 40,
    padding: 15,
    backgroundColor: '#f8f9fa',
    borderRadius: 8,
    width: '100%',
  },
  statusText: {
    fontSize: 14,
    color: '#666',
    marginBottom: 5,
  },
});

export default HomeScreen;''',
            'navigation/AppNavigator.js': '''import React from 'react';
import { NavigationContainer } from '@react-navigation/native';
import { createBottomTabNavigator } from '@react-navigation/bottom-tabs';
import { createStackNavigator } from '@react-navigation/stack';
import Icon from 'react-native-vector-icons/Ionicons';

import HomeScreen from '../screens/HomeScreen';
import ProfileScreen from '../screens/ProfileScreen';
import SettingsScreen from '../screens/SettingsScreen';
import WelcomeScreen from '../screens/WelcomeScreen';

const Tab = createBottomTabNavigator();
const Stack = createStackNavigator();

function TabNavigator() {
  return (
    <Tab.Navigator
      screenOptions={({ route }) => ({
        tabBarIcon: ({ focused, color, size }) => {
          let iconName;

          if (route.name === 'Home') {
            iconName = focused ? 'home' : 'home-outline';
          } else if (route.name === 'Profile') {
            iconName = focused ? 'person' : 'person-outline';
          } else if (route.name === 'Settings') {
            iconName = focused ? 'settings' : 'settings-outline';
          }

          return <Icon name={iconName} size={size} color={color} />;
        },
        tabBarActiveTintColor: '#007AFF',
        tabBarInactiveTintColor: 'gray',
      })}
    >
      <Tab.Screen name="Home" component={HomeScreen} />
      <Tab.Screen name="Profile" component={ProfileScreen} />
      <Tab.Screen name="Settings" component={SettingsScreen} />
    </Tab.Navigator>
  );
}

export default function AppNavigator() {
  return (
    <NavigationContainer>
      <Stack.Navigator initialRouteName="Welcome">
        <Stack.Screen 
          name="Welcome" 
          component={WelcomeScreen} 
          options={{ headerShown: false }}
        />
        <Stack.Screen 
          name="Main" 
          component={TabNavigator} 
          options={{ headerShown: false }}
        />
      </Stack.Navigator>
    </NavigationContainer>
  );
}''',
            'screens/ProfileScreen.js': '''import React from 'react';
import { View, Text, StyleSheet, SafeAreaView, ScrollView } from 'react-native';
import { useSelector, useDispatch } from 'react-redux';
import Button from '../components/Button';
import { setProfile } from '../store/userSlice';

const ProfileScreen = () => {
  const dispatch = useDispatch();
  const user = useSelector((state) => state.user);
  const settings = useSelector((state) => state.settings);

  const updateProfile = () => {
    dispatch(setProfile({
      name: 'John Doe',
      email: 'john.doe@example.com',
      avatar: 'https://via.placeholder.com/150'
    }));
  };

  return (
    <SafeAreaView style={[styles.container, settings.theme === 'dark' && styles.darkContainer]}>
      <ScrollView style={styles.scrollView}>
        <View style={styles.content}>
          <Text style={[styles.title, settings.theme === 'dark' && styles.darkText]}>Profile</Text>
          
          <View style={styles.profileCard}>
            <Text style={[styles.label, settings.theme === 'dark' && styles.darkText]}>Name:</Text>
            <Text style={[styles.value, settings.theme === 'dark' && styles.darkText]}>
              {user.profile.name || 'Not set'}
            </Text>
            
            <Text style={[styles.label, settings.theme === 'dark' && styles.darkText]}>Email:</Text>
            <Text style={[styles.value, settings.theme === 'dark' && styles.darkText]}>
              {user.profile.email || 'Not set'}
            </Text>
            
            <Text style={[styles.label, settings.theme === 'dark' && styles.darkText]}>Status:</Text>
            <Text style={[styles.value, settings.theme === 'dark' && styles.darkText]}>
              {user.isAuthenticated ? 'Authenticated' : 'Guest'}
            </Text>
          </View>
          
          <Button
            title="Update Profile"
            onPress={updateProfile}
            style={styles.button}
          />
        </View>
      </ScrollView>
    </SafeAreaView>
  );
};

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: '#fff',
  },
  darkContainer: {
    backgroundColor: '#1a1a1a',
  },
  scrollView: {
    flex: 1,
  },
  content: {
    padding: 20,
  },
  title: {
    fontSize: 28,
    fontWeight: 'bold',
    marginBottom: 30,
    textAlign: 'center',
    color: '#333',
  },
  darkText: {
    color: '#fff',
  },
  profileCard: {
    backgroundColor: '#f8f9fa',
    padding: 20,
    borderRadius: 12,
    marginBottom: 30,
  },
  label: {
    fontSize: 16,
    fontWeight: '600',
    color: '#333',
    marginTop: 15,
    marginBottom: 5,
  },
  value: {
    fontSize: 16,
    color: '#666',
    marginBottom: 10,
  },
  button: {
    marginTop: 20,
  },
});

export default ProfileScreen;''',
            'screens/SettingsScreen.js': '''import React from 'react';
import { View, Text, StyleSheet, SafeAreaView, ScrollView, Switch } from 'react-native';
import { useSelector, useDispatch } from 'react-redux';
import { toggleTheme, toggleNotifications } from '../store/settingsSlice';

const SettingsScreen = () => {
  const dispatch = useDispatch();
  const settings = useSelector((state) => state.settings);

  return (
    <SafeAreaView style={[styles.container, settings.theme === 'dark' && styles.darkContainer]}>
      <ScrollView style={styles.scrollView}>
        <View style={styles.content}>
          <Text style={[styles.title, settings.theme === 'dark' && styles.darkText]}>Settings</Text>
          
          <View style={styles.settingsCard}>
            <View style={styles.settingItem}>
              <Text style={[styles.settingLabel, settings.theme === 'dark' && styles.darkText]}>Dark Theme</Text>
              <Switch
                value={settings.theme === 'dark'}
                onValueChange={() => dispatch(toggleTheme())}
                trackColor={{ false: '#767577', true: '#81b0ff' }}
                thumbColor={settings.theme === 'dark' ? '#f5dd4b' : '#f4f3f4'}
              />
            </View>
            
            <View style={styles.settingItem}>
              <Text style={[styles.settingLabel, settings.theme === 'dark' && styles.darkText]}>Push Notifications</Text>
              <Switch
                value={settings.notifications.push}
                onValueChange={() => dispatch(toggleNotifications('push'))}
                trackColor={{ false: '#767577', true: '#81b0ff' }}
                thumbColor={settings.notifications.push ? '#f5dd4b' : '#f4f3f4'}
              />
            </View>
            
            <View style={styles.settingItem}>
              <Text style={[styles.settingLabel, settings.theme === 'dark' && styles.darkText]}>Email Notifications</Text>
              <Switch
                value={settings.notifications.email}
                onValueChange={() => dispatch(toggleNotifications('email'))}
                trackColor={{ false: '#767577', true: '#81b0ff' }}
                thumbColor={settings.notifications.email ? '#f5dd4b' : '#f4f3f4'}
              />
            </View>
          </View>
          
          <View style={styles.infoCard}>
            <Text style={[styles.infoTitle, settings.theme === 'dark' && styles.darkText]}>App Information</Text>
            <Text style={[styles.infoText, settings.theme === 'dark' && styles.darkText]}>Version: 1.0.0</Text>
            <Text style={[styles.infoText, settings.theme === 'dark' && styles.darkText]}>Build: React Native</Text>
          </View>
        </View>
      </ScrollView>
    </SafeAreaView>
  );
};

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: '#fff',
  },
  darkContainer: {
    backgroundColor: '#1a1a1a',
  },
  scrollView: {
    flex: 1,
  },
  content: {
    padding: 20,
  },
  title: {
    fontSize: 28,
    fontWeight: 'bold',
    marginBottom: 30,
    textAlign: 'center',
    color: '#333',
  },
  darkText: {
    color: '#fff',
  },
  settingsCard: {
    backgroundColor: '#f8f9fa',
    borderRadius: 12,
    marginBottom: 20,
  },
  settingItem: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    padding: 20,
    borderBottomWidth: 1,
    borderBottomColor: '#e9ecef',
  },
  settingLabel: {
    fontSize: 16,
    color: '#333',
  },
  infoCard: {
    backgroundColor: '#f8f9fa',
    padding: 20,
    borderRadius: 12,
  },
  infoTitle: {
    fontSize: 18,
    fontWeight: '600',
    marginBottom: 15,
    color: '#333',
  },
  infoText: {
    fontSize: 14,
    color: '#666',
    marginBottom: 5,
  },
});

export default SettingsScreen;''',
            'screens/WelcomeScreen.js': '''import React from 'react';
import { View, Text, StyleSheet, SafeAreaView } from 'react-native';
import Button from '../components/Button';

const WelcomeScreen = ({ navigation }) => {
  const handleGetStarted = () => {
    navigation.navigate('Main');
  };

  return (
    <SafeAreaView style={styles.container}>
      <View style={styles.content}>
        <Text style={styles.title}>Welcome!</Text>
        <Text style={styles.subtitle}>Get started with your React Native app</Text>
        
        <View style={styles.featureList}>
          <Text style={styles.feature}>• Cross-platform development</Text>
          <Text style={styles.feature}>• Native performance</Text>
          <Text style={styles.feature}>• Hot reloading</Text>
          <Text style={styles.feature}>• Rich ecosystem</Text>
        </View>
        
        <Button
          title="Get Started"
          onPress={handleGetStarted}
          style={styles.button}
        />
      </View>
    </SafeAreaView>
  );
};

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: '#007AFF',
  },
  content: {
    flex: 1,
    justifyContent: 'center',
    alignItems: 'center',
    padding: 20,
  },
  title: {
    fontSize: 36,
    fontWeight: 'bold',
    color: '#fff',
    marginBottom: 10,
  },
  subtitle: {
    fontSize: 18,
    color: '#fff',
    textAlign: 'center',
    marginBottom: 40,
    opacity: 0.9,
  },
  featureList: {
    marginBottom: 40,
  },
  feature: {
    fontSize: 16,
    color: '#fff',
    marginBottom: 10,
    opacity: 0.9,
  },
  button: {
    backgroundColor: '#fff',
    paddingHorizontal: 40,
  },
});

export default WelcomeScreen;''',
            'store/store.js': '''import { configureStore } from '@reduxjs/toolkit';
import userReducer from './userSlice';
import settingsReducer from './settingsSlice';

export const store = configureStore({
  reducer: {
    user: userReducer,
    settings: settingsReducer,
  },
});

export type RootState = ReturnType<typeof store.getState>;
export type AppDispatch = typeof store.dispatch;''',
            'store/userSlice.js': '''import { createSlice } from '@reduxjs/toolkit';

const initialState = {
  isAuthenticated: false,
  profile: {
    name: '',
    email: '',
    avatar: '',
  },
};

const userSlice = createSlice({
  name: 'user',
  initialState,
  reducers: {
    setProfile: (state, action) => {
      state.profile = { ...state.profile, ...action.payload };
    },
    setAuthenticated: (state, action) => {
      state.isAuthenticated = action.payload;
    },
    logout: (state) => {
      state.isAuthenticated = false;
      state.profile = initialState.profile;
    },
  },
});

export const { setProfile, setAuthenticated, logout } = userSlice.actions;
export default userSlice.reducer;''',
            'store/settingsSlice.js': '''import { createSlice } from '@reduxjs/toolkit';

const initialState = {
  theme: 'light',
  notifications: {
    push: true,
    email: false,
  },
  language: 'en',
};

const settingsSlice = createSlice({
  name: 'settings',
  initialState,
  reducers: {
    toggleTheme: (state) => {
      state.theme = state.theme === 'light' ? 'dark' : 'light';
    },
    toggleNotifications: (state, action) => {
      const type = action.payload;
      state.notifications[type] = !state.notifications[type];
    },
    setLanguage: (state, action) => {
      state.language = action.payload;
    },
  },
});

export const { toggleTheme, toggleNotifications, setLanguage } = settingsSlice.actions;
export default settingsSlice.reducer;''',
            'utils/NotificationManager.js': '''import { Alert } from 'react-native';

class NotificationManager {
  static async requestPermissions() {
    try {
      // For React Native, you would typically use a library like @react-native-async-storage/async-storage
      // or react-native-push-notification for actual notifications
      console.log('Notification permissions requested');
      return true;
    } catch (error) {
      console.error('Error requesting notification permissions:', error);
      return false;
    }
  }

  static async scheduleNotification(title, body, delay = 0) {
    try {
      // This is a mock implementation
      // In a real app, you would use a proper notification library
      setTimeout(() => {
        Alert.alert(title, body);
      }, delay);
      
      console.log(`Notification scheduled: ${title}`);
      return true;
    } catch (error) {
      console.error('Error scheduling notification:', error);
      return false;
    }
  }

  static async cancelNotification(id) {
    try {
      // Mock implementation
      console.log(`Notification ${id} cancelled`);
      return true;
    } catch (error) {
      console.error('Error cancelling notification:', error);
      return false;
    }
  }

  static async showLocalNotification(title, body) {
    try {
      Alert.alert(title, body);
      return true;
    } catch (error) {
      console.error('Error showing notification:', error);
      return false;
    }
  }
}

export default NotificationManager;''',
            'utils/PermissionManager.js': '''import { Alert, Linking } from 'react-native';

class PermissionManager {
  static async requestLocationPermission() {
    try {
      // Mock implementation for React Native
      // In a real app, you would use react-native-permissions or similar
      console.log('Location permission requested');
      return 'granted';
    } catch (error) {
      console.error('Error requesting location permission:', error);
      return 'denied';
    }
  }

  static async requestCameraPermission() {
    try {
      console.log('Camera permission requested');
      return 'granted';
    } catch (error) {
      console.error('Error requesting camera permission:', error);
      return 'denied';
    }
  }

  static async requestMediaLibraryPermission() {
    try {
      console.log('Media library permission requested');
      return 'granted';
    } catch (error) {
      console.error('Error requesting media library permission:', error);
      return 'denied';
    }
  }

  static async requestNotificationPermission() {
    try {
      console.log('Notification permission requested');
      return 'granted';
    } catch (error) {
      console.error('Error requesting notification permission:', error);
      return 'denied';
    }
  }

  static async openSettings() {
    try {
      await Linking.openSettings();
    } catch (error) {
      console.error('Error opening settings:', error);
      Alert.alert('Error', 'Could not open settings');
    }
  }

  static async checkPermission(permission) {
    try {
      // Mock implementation
      console.log(`Checking ${permission} permission`);
      return 'granted';
    } catch (error) {
      console.error(`Error checking ${permission} permission:`, error);
      return 'denied';
    }
  }
}

export default PermissionManager;'''
        }
    
    def get_supported_languages(self) -> List[Language]:
        """Get list of supported programming languages."""
        return [Language.JAVASCRIPT]
    
    def get_supported_project_types(self) -> List[ProjectType]:
        """Get list of supported project types."""
        return [ProjectType.MOBILE_APP]
    
    def list_supported_frameworks(self) -> List[str]:
        """List all supported mobile frameworks."""
        return list(self.frameworks.keys())
    
    def supports_project_type(self, project_type) -> bool:
        """Check if this generator supports the given project type."""
        # Import here to avoid circular imports
        from .interfaces import ProjectType
        return project_type == ProjectType.MOBILE_APP
    
    def supports_language(self, language) -> bool:
        """Check if this generator supports the given language."""
        # Import here to avoid circular imports
        from .interfaces import Language
        return language == Language.JAVASCRIPT
    
    def validate_request(self, request: CodeGenerationRequest) -> bool:
        """Validate if the request can be handled by this generator."""
        return (
            request.project_type == ProjectType.MOBILE_APP and
            request.language in self.get_supported_languages()
        )
    
    def generate_mobile_app(self, framework: str, project_name: str, output_dir: str) -> Dict[str, str]:
        """Generate a mobile application with the specified framework."""
        if framework not in self.frameworks:
            raise ValueError(f"Unsupported framework: {framework}")
        
        mobile_framework = self._initialize_framework(framework)
        return self._generate_project_files(mobile_framework, project_name, output_dir)
    
    def _initialize_framework(self, framework_name: str) -> MobileFramework:
        """Initialize a mobile framework by name."""
        if framework_name not in self.frameworks:
            raise ValueError(f"Unknown framework: {framework_name}")
        
        return self.frameworks[framework_name]
    
    def _generate_project_files(self, framework: MobileFramework, project_name: str, output_dir: str) -> Dict[str, str]:
        """Generate project files for the given framework."""
        import os
        
        generated_files = {}
        
        # Create project directory
        project_dir = os.path.join(output_dir, project_name)
        os.makedirs(project_dir, exist_ok=True)
        
        # Generate package.json
        package_json_content = self._generate_package_json_with_project_name(framework, project_name)
        package_json_path = os.path.join(project_dir, "package.json")
        with open(package_json_path, 'w', encoding='utf-8') as f:
            f.write(package_json_content)
        generated_files["package.json"] = package_json_path
        
        # Generate main app file
        app_content = framework.templates["App.js"]
        app_filename = "App.js"
        app_path = os.path.join(project_dir, app_filename)
        with open(app_path, 'w', encoding='utf-8') as f:
            f.write(app_content)
        generated_files[app_filename] = app_path
        
        # Generate README.md
        readme_content = self._generate_readme(framework, project_name)
        readme_path = os.path.join(project_dir, "README.md")
        with open(readme_path, 'w', encoding='utf-8') as f:
            f.write(readme_content)
        generated_files["README.md"] = readme_path
        
        # Generate additional framework-specific files
        if framework.name.lower() == "expo":
            # Generate app.json for Expo
            app_json_content = framework.templates["app.json"]
            app_json_path = os.path.join(project_dir, "app.json")
            with open(app_json_path, 'w', encoding='utf-8') as f:
                f.write(app_json_content.replace("mobile-app", project_name.lower().replace(' ', '-')))
            generated_files["app.json"] = app_json_path
        
        return generated_files
    
    def _generate_package_json_with_project_name(self, framework: MobileFramework, project_name: str) -> str:
        """Generate package.json content for the framework."""
        if framework.name.lower() == 'expo':
            package_data = {
                "name": project_name.lower().replace(' ', '-'),
                "version": "1.0.0",
                "main": "node_modules/expo/AppEntry.js",
                "scripts": {
                    "start": "expo start",
                    "android": "expo start --android",
                    "ios": "expo start --ios",
                    "web": "expo start --web"
                },
                "dependencies": {
                    "expo": "~49.0.15",
                    "expo-status-bar": "~1.6.0",
                    "react": "18.2.0",
                    "react-native": "0.72.6",
                    "@react-navigation/native": "^6.0.0",
                    "@react-navigation/stack": "^6.0.0",
                    "react-native-screens": "^3.22.0",
                    "react-native-safe-area-context": "^4.6.3"
                },
                "devDependencies": {
                    "@babel/core": "^7.20.0"
                },
                "private": True
            }
        else:  # React Native
            package_data = {
                "name": project_name.lower().replace(' ', '-'),
                "version": "0.0.1",
                "private": True,
                "scripts": {
                    "android": "react-native run-android",
                    "ios": "react-native run-ios",
                    "lint": "eslint .",
                    "start": "react-native start",
                    "test": "jest"
                },
                "dependencies": {
                    "react": "18.2.0",
                    "react-native": "0.72.6",
                    "@react-navigation/native": "^6.0.0",
                    "@react-navigation/stack": "^6.0.0",
                    "react-native-screens": "^3.22.0",
                    "react-native-safe-area-context": "^4.6.3"
                },
                "devDependencies": {
                    "@babel/core": "^7.20.0",
                    "@babel/preset-env": "^7.20.0",
                    "@babel/runtime": "^7.20.0",
                    "@react-native/eslint-config": "^0.72.0",
                    "@react-native/metro-config": "^0.72.0",
                    "@tsconfig/react-native": "^3.0.0",
                    "@types/react": "^18.0.24",
                    "@types/react-test-renderer": "^18.0.0",
                    "babel-jest": "^29.2.1",
                    "eslint": "^8.19.0",
                    "jest": "^29.2.1",
                    "metro-react-native-babel-preset": "0.76.8",
                    "prettier": "^2.4.1",
                    "react-test-renderer": "18.2.0",
                    "typescript": "4.8.4"
                },
                "jest": {
                    "preset": "react-native"
                }
            }
        
        import json
        return json.dumps(package_data, indent=2)
    
    def _generate_readme(self, framework: MobileFramework, project_name: str) -> str:
        """Generate README.md content for the project."""
        if framework.name.lower() == 'expo':
            return f"""# {project_name}

A mobile application built with Expo and React Native.

## Getting Started

### Prerequisites

- Node.js (version 16 or later)
- npm or yarn
- Expo CLI: `npm install -g @expo/cli`
- Expo Go app on your mobile device (for testing)

### Installation

1. Install dependencies:
   ```bash
   npm install
   ```

2. Start the development server:
   ```bash
   npm start
   ```

3. Scan the QR code with Expo Go app to run on your device

### Available Scripts

- `npm start` - Start the Expo development server
- `npm run android` - Run on Android device/emulator
- `npm run ios` - Run on iOS device/simulator
- `npm run web` - Run in web browser

### Building for Production

1. Build for Android:
   ```bash
   expo build:android
   ```

2. Build for iOS:
   ```bash
   expo build:ios
   ```

### Project Structure

```
{project_name}/
├── App.js              # Main application component
├── app.json           # Expo configuration
├── package.json       # Dependencies and scripts
├── components/        # Reusable components
├── screens/          # Screen components
├── navigation/       # Navigation configuration
└── assets/          # Images, fonts, etc.
```

## Learn More

- [Expo Documentation](https://docs.expo.dev/)
"""
        else:  # React Native
            return f"""# {project_name}

A mobile application built with React Native.

## Getting Started

### Prerequisites

- Node.js (version 16 or later)
- npm or yarn
- React Native CLI: `npm install -g react-native-cli`
- Android Studio (for Android development)
- Xcode (for iOS development, macOS only)

### Installation

1. Install dependencies:
   ```bash
   npm install
   ```

2. For iOS (macOS only):
   ```bash
   cd ios && pod install && cd ..
   ```

3. Start the Metro bundler:
   ```bash
   npm start
   ```

4. Run on device/simulator:
   ```bash
   # For Android
   npm run android
   
   # For iOS (macOS only)
   npm run ios
   ```

### Available Scripts

- `npm start` - Start the Metro bundler
- `npm run android` - Run on Android device/emulator
- `npm run ios` - Run on iOS device/simulator
- `npm run lint` - Run ESLint
- `npm test` - Run tests

### Project Structure

```
{project_name}/
├── App.js              # Main application component
├── package.json       # Dependencies and scripts
├── components/        # Reusable components
├── screens/          # Screen components
├── android/          # Android-specific code
├── ios/              # iOS-specific code
└── __tests__/        # Test files
```

## Learn More

- [React Native Documentation](https://reactnative.dev/docs/getting-started)
"""