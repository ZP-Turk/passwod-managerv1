import React, { useState, useEffect, useRef } from 'react';
import {
  View,
  Text,
  TextInput,
  TouchableOpacity,
  StyleSheet,
  Animated,
  Dimensions,
  StatusBar,
  KeyboardAvoidingView,
  Platform,
} from 'react-native';
import axios from 'axios';

const { width, height } = Dimensions.get('window');
const API_URL = 'http://3.136.152.101:8000';

export default function MasterSetupScreen({ navigation }) {
  const [password, setPassword] = useState('');
  const [confirmPassword, setConfirmPassword] = useState('');
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);

  const fadeAnim = useRef(new Animated.Value(0)).current;
  const slideAnim = useRef(new Animated.Value(40)).current;
  const glowAnim = useRef(new Animated.Value(0)).current;
  const scanAnim = useRef(new Animated.Value(-height)).current;

  useEffect(() => {
    Animated.stagger(200, [
      Animated.timing(fadeAnim, { toValue: 1, duration: 800, useNativeDriver: true }),
      Animated.timing(slideAnim, { toValue: 0, duration: 600, useNativeDriver: true }),
    ]).start();

    Animated.loop(
      Animated.sequence([
        Animated.timing(glowAnim, { toValue: 1, duration: 1500, useNativeDriver: false }),
        Animated.timing(glowAnim, { toValue: 0, duration: 1500, useNativeDriver: false }),
      ])
    ).start();

    Animated.loop(
      Animated.timing(scanAnim, { toValue: height, duration: 3000, useNativeDriver: true })
    ).start();
  }, []);

  const borderColor = glowAnim.interpolate({
    inputRange: [0, 1],
    outputRange: ['#00ff4120', '#00ff41aa'],
  });

  const handleSetup = async () => {
    setError('');
    if (!password || !confirmPassword) {
      setError('All fields required.');
      return;
    }
    if (password !== confirmPassword) {
      setError('Passwords do not match.');
      return;
    }
    if (password.length < 8) {
      setError('Minimum 8 characters required.');
      return;
    }
    setLoading(true);
    try {
      const res = await axios.post(`${API_URL}/master/setup`, { password });
      if (res.data.message) {
        navigation.replace('MasterLogin');
      } else {
        setError(res.data.error || 'Setup failed.');
      }
    } catch (e) {
      setError('Could not connect to server.');
    } finally {
      setLoading(false);
    }
  };

  return (
    <KeyboardAvoidingView
      style={styles.container}
      behavior={Platform.OS === 'ios' ? 'padding' : undefined}
    >
      <StatusBar barStyle="light-content" backgroundColor="#000" />

      {/* Scan line effect */}
      <Animated.View
        style={[styles.scanLine, { transform: [{ translateY: scanAnim }] }]}
        pointerEvents="none"
      />

      {/* Grid background */}
      <View style={styles.grid} pointerEvents="none">
        {Array.from({ length: 20 }).map((_, i) => (
          <View key={i} style={styles.gridLine} />
        ))}
      </View>

      <Animated.View style={[styles.content, { opacity: fadeAnim, transform: [{ translateY: slideAnim }] }]}>
        {/* Header */}
        <View style={styles.header}>
          <Text style={styles.tag}>// INITIALIZE</Text>
          <Text style={styles.title}>VAULT{'\n'}SETUP</Text>
          <Text style={styles.subtitle}>ESTABLISH MASTER CREDENTIALS</Text>
          <View style={styles.divider} />
        </View>

        {/* Form */}
        <Animated.View style={[styles.formCard, { borderColor }]}>
          <Text style={styles.label}>MASTER PASSWORD</Text>
          <TextInput
            style={styles.input}
            placeholder="••••••••••••"
            placeholderTextColor="#00ff4133"
            secureTextEntry
            value={password}
            onChangeText={setPassword}
            autoCapitalize="none"
          />

          <Text style={[styles.label, { marginTop: 16 }]}>CONFIRM PASSWORD</Text>
          <TextInput
            style={styles.input}
            placeholder="••••••••••••"
            placeholderTextColor="#00ff4133"
            secureTextEntry
            value={confirmPassword}
            onChangeText={setConfirmPassword}
            autoCapitalize="none"
          />

          {error ? <Text style={styles.error}>{error}</Text> : null}

          <TouchableOpacity
            style={[styles.button, loading && styles.buttonDisabled]}
            onPress={handleSetup}
            disabled={loading}
            activeOpacity={0.8}
          >
            <Text style={styles.buttonText}>
              {loading ? 'INITIALIZING...' : '[ INITIALIZE VAULT ]'}
            </Text>
          </TouchableOpacity>
        </Animated.View>

        <Text style={styles.warning}>
          ⚠ THIS PASSWORD CANNOT BE RECOVERED
        </Text>
      </Animated.View>
    </KeyboardAvoidingView>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: '#000',
  },
  scanLine: {
    position: 'absolute',
    width: '100%',
    height: 2,
    backgroundColor: '#00ff4108',
    zIndex: 1,
  },
  grid: {
    position: 'absolute',
    top: 0, left: 0, right: 0, bottom: 0,
    flexDirection: 'column',
    justifyContent: 'space-between',
  },
  gridLine: {
    height: 1,
    backgroundColor: '#00ff410a',
  },
  content: {
    flex: 1,
    paddingHorizontal: 28,
    justifyContent: 'center',
  },
  header: {
    marginBottom: 32,
  },
  tag: {
    fontFamily: Platform.OS === 'ios' ? 'Courier New' : 'monospace',
    fontSize: 11,
    color: '#00ff4166',
    letterSpacing: 3,
    marginBottom: 8,
  },
  title: {
    fontFamily: Platform.OS === 'ios' ? 'Courier New' : 'monospace',
    fontSize: 52,
    fontWeight: '900',
    color: '#00ff41',
    lineHeight: 54,
    letterSpacing: -1,
  },
  subtitle: {
    fontFamily: Platform.OS === 'ios' ? 'Courier New' : 'monospace',
    fontSize: 10,
    color: '#00ff4166',
    letterSpacing: 4,
    marginTop: 8,
  },
  divider: {
    height: 2,
    backgroundColor: '#00ff41',
    marginTop: 16,
    width: 60,
  },
  formCard: {
    borderWidth: 1,
    borderRadius: 2,
    padding: 24,
    backgroundColor: '#00ff410a',
  },
  label: {
    fontFamily: Platform.OS === 'ios' ? 'Courier New' : 'monospace',
    fontSize: 10,
    color: '#00ff4199',
    letterSpacing: 3,
    marginBottom: 8,
  },
  input: {
    borderBottomWidth: 1,
    borderBottomColor: '#00ff4144',
    paddingVertical: 10,
    fontSize: 18,
    color: '#00ff41',
    fontFamily: Platform.OS === 'ios' ? 'Courier New' : 'monospace',
    letterSpacing: 4,
  },
  error: {
    fontFamily: Platform.OS === 'ios' ? 'Courier New' : 'monospace',
    color: '#ff4444',
    fontSize: 11,
    marginTop: 12,
    letterSpacing: 1,
  },
  button: {
    marginTop: 28,
    borderWidth: 2,
    borderColor: '#00ff41',
    paddingVertical: 16,
    alignItems: 'center',
    backgroundColor: '#00ff4110',
  },
  buttonDisabled: {
    opacity: 0.4,
  },
  buttonText: {
    fontFamily: Platform.OS === 'ios' ? 'Courier New' : 'monospace',
    color: '#00ff41',
    fontSize: 13,
    fontWeight: '900',
    letterSpacing: 2,
  },
  warning: {
    fontFamily: Platform.OS === 'ios' ? 'Courier New' : 'monospace',
    color: '#ff444466',
    fontSize: 10,
    textAlign: 'center',
    marginTop: 20,
    letterSpacing: 2,
  },
});