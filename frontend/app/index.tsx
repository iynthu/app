import React, { useState, useRef } from 'react';
import {
  Text,
  View,
  StyleSheet,
  TouchableOpacity,
  Image,
  ScrollView,
  ActivityIndicator,
  Alert,
  Platform,
} from 'react-native';
import * as ImagePicker from 'expo-image-picker';
import { Ionicons } from '@expo/vector-icons';
import { SafeAreaView } from 'react-native-safe-area-context';

const EXPO_PUBLIC_BACKEND_URL = process.env.EXPO_PUBLIC_BACKEND_URL;

const isWeb = Platform.OS === 'web';

export default function Index() {
  const [personImage, setPersonImage] = useState<string | null>(null);
  const [garmentImage, setGarmentImage] = useState<string | null>(null);
  const [resultImage, setResultImage] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);
  
  // Refs for web file inputs
  const personInputRef = useRef<HTMLInputElement>(null);
  const garmentInputRef = useRef<HTMLInputElement>(null);

  // Convert file to base64 (for web)
  const fileToBase64 = (file: File): Promise<string> => {
    return new Promise((resolve, reject) => {
      const reader = new FileReader();
      reader.readAsDataURL(file);
      reader.onload = () => resolve(reader.result as string);
      reader.onerror = (error) => reject(error);
    });
  };

  // Handle web file input
  const handleWebFileInput = async (
    event: any,
    type: 'person' | 'garment'
  ) => {
    const file = event.target.files?.[0];
    if (!file) return;

    // Check if it's an image
    if (!file.type.startsWith('image/')) {
      Alert.alert('Invalid File', 'Please select an image file.');
      return;
    }

    try {
      const base64 = await fileToBase64(file);
      
      if (type === 'person') {
        setPersonImage(base64);
        setResultImage(null);
      } else {
        setGarmentImage(base64);
        setResultImage(null);
      }
    } catch (error) {
      console.error('Error reading file:', error);
      Alert.alert('Error', 'Failed to read the image file.');
    }
  };

  // Request permissions
  const requestPermissions = async () => {
    if (Platform.OS !== 'web') {
      const cameraPermission = await ImagePicker.requestCameraPermissionsAsync();
      const mediaPermission = await ImagePicker.requestMediaLibraryPermissionsAsync();
      
      if (cameraPermission.status !== 'granted' || mediaPermission.status !== 'granted') {
        Alert.alert(
          'Permissions Required',
          'Camera and media library permissions are needed to use this app.',
          [{ text: 'OK' }]
        );
        return false;
      }
    }
    return true;
  };

  // Show image source options (mobile only)
  const showImageSourceOptions = (type: 'person' | 'garment') => {
    if (isWeb) {
      // On web, directly trigger file input
      if (type === 'person') {
        personInputRef.current?.click();
      } else {
        garmentInputRef.current?.click();
      }
      return;
    }
    
    // Mobile: show camera/gallery options
    Alert.alert(
      'Select Image Source',
      'Choose where to get the image from:',
      [
        {
          text: 'Camera',
          onPress: () => pickImage(type, 'camera'),
        },
        {
          text: 'Gallery',
          onPress: () => pickImage(type, 'library'),
        },
        {
          text: 'Cancel',
          style: 'cancel',
        },
      ],
      { cancelable: true }
    );
  };

  // Pick image from camera or library
  const pickImage = async (
    type: 'person' | 'garment',
    source: 'camera' | 'library'
  ) => {
    const hasPermission = await requestPermissions();
    if (!hasPermission) return;

    try {
      let result;
      
      if (source === 'camera') {
        result = await ImagePicker.launchCameraAsync({
          mediaTypes: ['images'],
          allowsEditing: true,
          aspect: [3, 4],
          quality: 0.8,
          base64: true,
        });
      } else {
        result = await ImagePicker.launchImageLibraryAsync({
          mediaTypes: ['images'],
          allowsEditing: true,
          aspect: [3, 4],
          quality: 0.8,
          base64: true,
        });
      }

      if (!result.canceled && result.assets[0]) {
        const base64Image = `data:image/jpeg;base64,${result.assets[0].base64}`;
        
        if (type === 'person') {
          setPersonImage(base64Image);
          setResultImage(null); // Reset result when changing inputs
        } else {
          setGarmentImage(base64Image);
          setResultImage(null); // Reset result when changing inputs
        }
      }
    } catch (error) {
      console.error('Error picking image:', error);
      Alert.alert('Error', 'Failed to pick image. Please try again.');
    }
  };

  // Perform virtual try-on
  const performTryOn = async () => {
    if (!personImage || !garmentImage) {
      Alert.alert('Missing Images', 'Please select both person and garment images.');
      return;
    }

    setLoading(true);
    setResultImage(null);

    try {
      const response = await fetch(`${EXPO_PUBLIC_BACKEND_URL}/api/try-on`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          person_image: personImage,
          garment_image: garmentImage,
        }),
      });

      const data = await response.json();

      if (data.success && data.result_image) {
        setResultImage(data.result_image);
        Alert.alert('Success!', 'Virtual try-on completed!');
      } else {
        Alert.alert('Error', data.message || 'Failed to perform virtual try-on.');
      }
    } catch (error) {
      console.error('Error performing try-on:', error);
      Alert.alert('Error', 'Network error. Please check your connection and try again.');
    } finally {
      setLoading(false);
    }
  };

  // Reset all
  const resetAll = () => {
    setPersonImage(null);
    setGarmentImage(null);
    setResultImage(null);
  };

  return (
    <SafeAreaView style={styles.container} edges={['top', 'left', 'right']}>
      {/* Hidden file inputs for web */}
      {isWeb && (
        <>
          <input
            ref={personInputRef as any}
            type="file"
            accept="image/*"
            style={{ display: 'none' }}
            onChange={(e) => handleWebFileInput(e, 'person')}
          />
          <input
            ref={garmentInputRef as any}
            type="file"
            accept="image/*"
            style={{ display: 'none' }}
            onChange={(e) => handleWebFileInput(e, 'garment')}
          />
        </>
      )}
      
      <ScrollView
        contentContainerStyle={styles.scrollContent}
        showsVerticalScrollIndicator={false}
      >
        {/* Header */}
        <View style={styles.header}>
          <Ionicons name="shirt" size={32} color="#6366f1" />
          <Text style={styles.title}>Virtual Try-On</Text>
          <Text style={styles.subtitle}>See how clothes look on you!</Text>
        </View>

        {/* Input Section */}
        <View style={styles.inputSection}>
          {/* Person Image */}
          <View style={styles.imageContainer}>
            <Text style={styles.label}>Your Photo</Text>
            <TouchableOpacity
              style={styles.imagePicker}
              onPress={() => showImageSourceOptions('person')}
              activeOpacity={0.7}
            >
              {personImage ? (
                <Image source={{ uri: personImage }} style={styles.image} />
              ) : (
                <View style={styles.placeholder}>
                  <Ionicons name="person" size={48} color="#9ca3af" />
                  <Text style={styles.placeholderText}>Tap to add</Text>
                </View>
              )}
            </TouchableOpacity>
          </View>

          {/* Garment Image */}
          <View style={styles.imageContainer}>
            <Text style={styles.label}>Clothing</Text>
            <TouchableOpacity
              style={styles.imagePicker}
              onPress={() => showImageSourceOptions('garment')}
              activeOpacity={0.7}
            >
              {garmentImage ? (
                <Image source={{ uri: garmentImage }} style={styles.image} />
              ) : (
                <View style={styles.placeholder}>
                  <Ionicons name="shirt-outline" size={48} color="#9ca3af" />
                  <Text style={styles.placeholderText}>Tap to add</Text>
                </View>
              )}
            </TouchableOpacity>
          </View>
        </View>

        {/* Action Buttons */}
        <View style={styles.buttonContainer}>
          <TouchableOpacity
            style={[
              styles.tryOnButton,
              (!personImage || !garmentImage || loading) && styles.buttonDisabled,
            ]}
            onPress={performTryOn}
            disabled={!personImage || !garmentImage || loading}
            activeOpacity={0.8}
          >
            {loading ? (
              <ActivityIndicator color="#fff" size="small" />
            ) : (
              <>
                <Ionicons name="sparkles" size={20} color="#fff" />
                <Text style={styles.tryOnButtonText}>Try It On</Text>
              </>
            )}
          </TouchableOpacity>

          {(personImage || garmentImage || resultImage) && (
            <TouchableOpacity
              style={styles.resetButton}
              onPress={resetAll}
              disabled={loading}
              activeOpacity={0.8}
            >
              <Ionicons name="refresh" size={20} color="#6366f1" />
              <Text style={styles.resetButtonText}>Reset</Text>
            </TouchableOpacity>
          )}
        </View>

        {/* Loading Message */}
        {loading && (
          <View style={styles.loadingContainer}>
            <Text style={styles.loadingText}>Processing your try-on...</Text>
            <Text style={styles.loadingSubtext}>This may take 10-20 seconds</Text>
          </View>
        )}

        {/* Result Section */}
        {resultImage && !loading && (
          <View style={styles.resultSection}>
            <View style={styles.resultHeader}>
              <Ionicons name="checkmark-circle" size={24} color="#10b981" />
              <Text style={styles.resultTitle}>Your Try-On Result</Text>
            </View>
            <View style={styles.resultImageContainer}>
              <Image source={{ uri: resultImage }} style={styles.resultImage} />
            </View>
          </View>
        )}

        {/* Instructions */}
        {!personImage && !garmentImage && (
          <View style={styles.instructions}>
            <Text style={styles.instructionsTitle}>How it works:</Text>
            <View style={styles.instructionItem}>
              <Text style={styles.instructionNumber}>1</Text>
              <Text style={styles.instructionText}>Upload or take a photo of yourself</Text>
            </View>
            <View style={styles.instructionItem}>
              <Text style={styles.instructionNumber}>2</Text>
              <Text style={styles.instructionText}>Add a photo of the t-shirt/clothing</Text>
            </View>
            <View style={styles.instructionItem}>
              <Text style={styles.instructionNumber}>3</Text>
              <Text style={styles.instructionText}>Tap "Try It On" to see the magic!</Text>
            </View>
          </View>
        )}
      </ScrollView>
    </SafeAreaView>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: '#f9fafb',
  },
  scrollContent: {
    padding: 16,
    paddingBottom: 32,
    maxWidth: 1200,
    width: '100%',
    alignSelf: 'center',
  },
  header: {
    alignItems: 'center',
    paddingVertical: 24,
    paddingHorizontal: 16,
    backgroundColor: '#fff',
    borderRadius: 16,
    marginBottom: 24,
    shadowColor: '#000',
    shadowOffset: { width: 0, height: 2 },
    shadowOpacity: 0.05,
    shadowRadius: 8,
    elevation: 2,
  },
  title: {
    fontSize: 28,
    fontWeight: 'bold',
    color: '#1f2937',
    marginTop: 12,
  },
  subtitle: {
    fontSize: 14,
    color: '#6b7280',
    marginTop: 4,
  },
  inputSection: {
    flexDirection: 'row',
    gap: 12,
    marginBottom: 24,
  },
  imageContainer: {
    flex: 1,
  },
  label: {
    fontSize: 16,
    fontWeight: '600',
    color: '#374151',
    marginBottom: 8,
  },
  imagePicker: {
    aspectRatio: 3 / 4,
    backgroundColor: '#fff',
    borderRadius: 12,
    overflow: 'hidden',
    borderWidth: 2,
    borderColor: '#e5e7eb',
    borderStyle: 'dashed',
    maxHeight: 400,
  },
  image: {
    width: '100%',
    height: '100%',
    resizeMode: 'cover',
  },
  placeholder: {
    flex: 1,
    alignItems: 'center',
    justifyContent: 'center',
    gap: 8,
  },
  placeholderText: {
    fontSize: 14,
    color: '#9ca3af',
  },
  buttonContainer: {
    gap: 12,
    marginBottom: 24,
  },
  tryOnButton: {
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'center',
    backgroundColor: '#6366f1',
    paddingVertical: 16,
    paddingHorizontal: 24,
    borderRadius: 12,
    gap: 8,
    shadowColor: '#6366f1',
    shadowOffset: { width: 0, height: 4 },
    shadowOpacity: 0.3,
    shadowRadius: 8,
    elevation: 4,
  },
  tryOnButtonText: {
    fontSize: 18,
    fontWeight: '700',
    color: '#fff',
  },
  buttonDisabled: {
    backgroundColor: '#d1d5db',
    shadowOpacity: 0,
  },
  resetButton: {
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'center',
    backgroundColor: '#fff',
    paddingVertical: 12,
    paddingHorizontal: 24,
    borderRadius: 12,
    gap: 8,
    borderWidth: 2,
    borderColor: '#6366f1',
  },
  resetButtonText: {
    fontSize: 16,
    fontWeight: '600',
    color: '#6366f1',
  },
  loadingContainer: {
    alignItems: 'center',
    padding: 24,
    backgroundColor: '#fff',
    borderRadius: 12,
    marginBottom: 24,
  },
  loadingText: {
    fontSize: 16,
    fontWeight: '600',
    color: '#374151',
    marginTop: 8,
  },
  loadingSubtext: {
    fontSize: 14,
    color: '#9ca3af',
    marginTop: 4,
  },
  resultSection: {
    backgroundColor: '#fff',
    borderRadius: 16,
    padding: 16,
    marginBottom: 24,
    shadowColor: '#000',
    shadowOffset: { width: 0, height: 2 },
    shadowOpacity: 0.05,
    shadowRadius: 8,
    elevation: 2,
  },
  resultHeader: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: 8,
    marginBottom: 16,
  },
  resultTitle: {
    fontSize: 18,
    fontWeight: '700',
    color: '#1f2937',
  },
  resultImageContainer: {
    borderRadius: 12,
    overflow: 'hidden',
    backgroundColor: '#f3f4f6',
  },
  resultImage: {
    width: '100%',
    aspectRatio: 3 / 4,
    resizeMode: 'contain',
  },
  instructions: {
    backgroundColor: '#eff6ff',
    borderRadius: 12,
    padding: 16,
    borderLeftWidth: 4,
    borderLeftColor: '#6366f1',
  },
  instructionsTitle: {
    fontSize: 16,
    fontWeight: '700',
    color: '#1e40af',
    marginBottom: 12,
  },
  instructionItem: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: 12,
    marginBottom: 8,
  },
  instructionNumber: {
    width: 28,
    height: 28,
    backgroundColor: '#6366f1',
    borderRadius: 14,
    color: '#fff',
    fontSize: 14,
    fontWeight: '700',
    textAlign: 'center',
    lineHeight: 28,
  },
  instructionText: {
    flex: 1,
    fontSize: 14,
    color: '#1e40af',
  },
});