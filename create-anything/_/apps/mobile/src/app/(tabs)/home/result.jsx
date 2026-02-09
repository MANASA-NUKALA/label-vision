import { View, Text, useColorScheme, ScrollView } from "react-native";
import { useSafeAreaInsets } from "react-native-safe-area-context";
import { StatusBar } from "expo-status-bar";
import { useRouter } from "expo-router";
import { useEffect } from "react";
import {
  Volume2,
  FileText,
  RotateCcw,
  AlertTriangle,
} from "lucide-react-native";
import HapticButton from "@/components/HapticButton";
import { speak } from "@/utils/tts";
import { successHaptic } from "@/utils/haptics";
import { useScanStore } from "@/utils/scanStore";
import {
  useFonts,
  Inter_600SemiBold,
  Inter_500Medium,
  Inter_400Regular,
} from "@expo-google-fonts/inter";

export default function ResultScreen() {
  const insets = useSafeAreaInsets();
  const router = useRouter();
  const colorScheme = useColorScheme();
  const isDark = colorScheme === "dark";
  const { settings, currentScan, addScan } = useScanStore();

  const [fontsLoaded] = useFonts({
    Inter_600SemiBold,
    Inter_500Medium,
    Inter_400Regular,
  });

  useEffect(() => {
    if (currentScan) {
      addScan(currentScan);

      if (settings.hapticsEnabled) {
        successHaptic();
      }

      if (settings.voiceEnabled) {
        const summary = `${currentScan.product}. Expires ${currentScan.expiry}. ${currentScan.warnings.length > 0 ? "Warning: " + currentScan.warnings.join(". ") : "No warnings"}`;
        speak(summary);
      }
    }
  }, [currentScan]);

  if (!fontsLoaded || !currentScan) {
    return null;
  }

  const playSummary = () => {
    const summary = `${currentScan.product}. Expires ${currentScan.expiry}. ${currentScan.warnings.length > 0 ? "Warning: " + currentScan.warnings.join(". ") : "No warnings"}`;
    speak(summary);
  };

  return (
    <View
      style={{
        flex: 1,
        backgroundColor: isDark ? "rgba(0, 0, 0, 0.6)" : "rgba(0, 0, 0, 0.3)",
      }}
    >
      <StatusBar style="light" />

      <ScrollView
        style={{ flex: 1 }}
        contentContainerStyle={{
          flexGrow: 1,
          paddingTop: insets.top + 40,
          paddingHorizontal: 20,
          paddingBottom: insets.bottom + 20,
        }}
        showsVerticalScrollIndicator={false}
      >
        {/* Result Card */}
        <View
          style={{
            backgroundColor: isDark ? "#1E1E1E" : "#FFFFFF",
            borderRadius: 20,
            padding: 24,
            shadowColor: "#000",
            shadowOffset: { width: 0, height: 8 },
            shadowOpacity: 0.3,
            shadowRadius: 16,
            elevation: 12,
          }}
        >
          {/* Header */}
          <Text
            style={{
              fontSize: 28,
              fontFamily: "Inter_600SemiBold",
              color: isDark ? "#FFFFFF" : "#000000",
              marginBottom: 24,
              textAlign: "center",
            }}
          >
            Scan Results
          </Text>

          {/* Product Name */}
          <View style={{ marginBottom: 20 }}>
            <Text
              style={{
                fontSize: 16,
                fontFamily: "Inter_500Medium",
                color: isDark ? "#9CA3AF" : "#6B7280",
                marginBottom: 6,
              }}
            >
              Product
            </Text>
            <Text
              style={{
                fontSize: 24,
                fontFamily: "Inter_600SemiBold",
                color: isDark ? "#FFFFFF" : "#000000",
              }}
            >
              {currentScan.product}
            </Text>
          </View>

          {/* Expiry Date */}
          <View style={{ marginBottom: 20 }}>
            <Text
              style={{
                fontSize: 16,
                fontFamily: "Inter_500Medium",
                color: isDark ? "#9CA3AF" : "#6B7280",
                marginBottom: 6,
              }}
            >
              Expiry Date
            </Text>
            <Text
              style={{
                fontSize: 22,
                fontFamily: "Inter_600SemiBold",
                color: "#22C55E",
              }}
            >
              {currentScan.expiry}
            </Text>
          </View>

          {/* Warnings */}
          {currentScan.warnings && currentScan.warnings.length > 0 && (
            <View style={{ marginBottom: 20 }}>
              <Text
                style={{
                  fontSize: 16,
                  fontFamily: "Inter_500Medium",
                  color: isDark ? "#9CA3AF" : "#6B7280",
                  marginBottom: 6,
                }}
              >
                Warnings
              </Text>
              {currentScan.warnings.map((warning, index) => (
                <View
                  key={index}
                  style={{
                    flexDirection: "row",
                    alignItems: "center",
                    backgroundColor: "#FEF2F2",
                    padding: 12,
                    borderRadius: 8,
                    marginBottom: 8,
                  }}
                >
                  <AlertTriangle
                    size={20}
                    color="#EF4444"
                    style={{ marginRight: 8 }}
                  />
                  <Text
                    style={{
                      fontSize: 18,
                      fontFamily: "Inter_400Regular",
                      color: "#991B1B",
                      flex: 1,
                    }}
                  >
                    {warning}
                  </Text>
                </View>
              ))}
            </View>
          )}

          {/* Confidence */}
          {currentScan.confidence && (
            <View style={{ marginBottom: 24 }}>
              <Text
                style={{
                  fontSize: 16,
                  fontFamily: "Inter_500Medium",
                  color: isDark ? "#9CA3AF" : "#6B7280",
                  marginBottom: 6,
                }}
              >
                Confidence
              </Text>
              <Text
                style={{
                  fontSize: 20,
                  fontFamily: "Inter_600SemiBold",
                  color: "#3B82F6",
                }}
              >
                {(currentScan.confidence * 100).toFixed(0)}%
              </Text>
            </View>
          )}

          {/* Action Buttons */}
          <View style={{ gap: 12 }}>
            <HapticButton
              onPress={playSummary}
              style={{
                backgroundColor: "#3B82F6",
                borderRadius: 12,
                paddingVertical: 16,
                flexDirection: "row",
                alignItems: "center",
                justifyContent: "center",
              }}
            >
              <Volume2 size={24} color="#FFFFFF" style={{ marginRight: 8 }} />
              <Text
                style={{
                  fontSize: 18,
                  fontFamily: "Inter_600SemiBold",
                  color: "#FFFFFF",
                }}
              >
                Play Summary
              </Text>
            </HapticButton>

            <HapticButton
              onPress={() => router.push("/(tabs)/home/full-label")}
              style={{
                backgroundColor: isDark ? "#333333" : "#F6F6F6",
                borderRadius: 12,
                paddingVertical: 16,
                flexDirection: "row",
                alignItems: "center",
                justifyContent: "center",
              }}
            >
              <FileText
                size={24}
                color={isDark ? "#FFFFFF" : "#000000"}
                style={{ marginRight: 8 }}
              />
              <Text
                style={{
                  fontSize: 18,
                  fontFamily: "Inter_600SemiBold",
                  color: isDark ? "#FFFFFF" : "#000000",
                }}
              >
                View Full Label
              </Text>
            </HapticButton>

            <HapticButton
              onPress={() => router.push("/(tabs)/home")}
              style={{
                backgroundColor: isDark ? "#333333" : "#F6F6F6",
                borderRadius: 12,
                paddingVertical: 16,
                flexDirection: "row",
                alignItems: "center",
                justifyContent: "center",
              }}
            >
              <RotateCcw
                size={24}
                color={isDark ? "#FFFFFF" : "#000000"}
                style={{ marginRight: 8 }}
              />
              <Text
                style={{
                  fontSize: 18,
                  fontFamily: "Inter_600SemiBold",
                  color: isDark ? "#FFFFFF" : "#000000",
                }}
              >
                Scan Again
              </Text>
            </HapticButton>
          </View>
        </View>
      </ScrollView>
    </View>
  );
}
