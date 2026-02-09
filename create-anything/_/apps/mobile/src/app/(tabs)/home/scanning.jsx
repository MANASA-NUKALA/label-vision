import { View, Text, useColorScheme, Animated } from "react-native";
import { StatusBar } from "expo-status-bar";
import { useRouter } from "expo-router";
import { useEffect, useRef } from "react";
import { speak } from "@/utils/tts";
import { getMockScanResult } from "@/utils/mockData";
import { useScanStore } from "@/utils/scanStore";
import {
  useFonts,
  Inter_600SemiBold,
  Inter_500Medium,
} from "@expo-google-fonts/inter";

export default function ScanningScreen() {
  const router = useRouter();
  const colorScheme = useColorScheme();
  const isDark = colorScheme === "dark";
  const { settings, setCurrentScan } = useScanStore();

  const spinAnimation = useRef(new Animated.Value(0)).current;
  const pulseAnimation = useRef(new Animated.Value(1)).current;

  const [fontsLoaded] = useFonts({
    Inter_600SemiBold,
    Inter_500Medium,
  });

  useEffect(() => {
    if (settings.voiceEnabled) {
      speak("Processing, please wait");
    }

    // Spinning loader animation
    Animated.loop(
      Animated.timing(spinAnimation, {
        toValue: 1,
        duration: 2000,
        useNativeDriver: true,
      }),
    ).start();

    // Pulse animation
    Animated.loop(
      Animated.sequence([
        Animated.timing(pulseAnimation, {
          toValue: 1.2,
          duration: 1000,
          useNativeDriver: true,
        }),
        Animated.timing(pulseAnimation, {
          toValue: 1,
          duration: 1000,
          useNativeDriver: true,
        }),
      ]),
    ).start();

    // Simulate OCR processing, then navigate to result
    const timer = setTimeout(() => {
      const scanResult = getMockScanResult();
      setCurrentScan(scanResult);
      router.replace("/(tabs)/home/result");
    }, 2500);

    return () => clearTimeout(timer);
  }, []);

  if (!fontsLoaded) {
    return null;
  }

  const spin = spinAnimation.interpolate({
    inputRange: [0, 1],
    outputRange: ["0deg", "360deg"],
  });

  return (
    <View
      style={{
        flex: 1,
        backgroundColor: isDark ? "#121212" : "#FFFFFF",
        justifyContent: "center",
        alignItems: "center",
      }}
    >
      <StatusBar style={isDark ? "light" : "dark"} />

      {/* Circular Loader */}
      <Animated.View
        style={{
          width: 100,
          height: 100,
          borderRadius: 50,
          borderWidth: 6,
          borderColor: "rgba(59, 130, 246, 0.2)",
          borderTopColor: "#3B82F6",
          transform: [{ rotate: spin }, { scale: pulseAnimation }],
          marginBottom: 32,
        }}
      />

      {/* Loading Text */}
      <Text
        style={{
          fontSize: 24,
          fontFamily: "Inter_600SemiBold",
          color: isDark ? "#FFFFFF" : "#000000",
          marginBottom: 12,
        }}
      >
        Analyzing label...
      </Text>

      <Text
        style={{
          fontSize: 18,
          fontFamily: "Inter_500Medium",
          color: isDark ? "#9CA3AF" : "#6B7280",
        }}
      >
        Please wait
      </Text>
    </View>
  );
}
