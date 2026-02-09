// Simple TTS using Web Speech API for web, silent for native
// For production, integrate expo-speech or similar native TTS

let isSpeaking = false;

export const speak = async (text, options = {}) => {
  if (typeof window !== "undefined" && "speechSynthesis" in window) {
    if (isSpeaking) {
      window.speechSynthesis.cancel();
    }

    isSpeaking = true;

    return new Promise((resolve) => {
      const utterance = new SpeechSynthesisUtterance(text);
      utterance.lang = "en-US";
      utterance.pitch = options.pitch || 1.0;
      utterance.rate = options.rate || 0.9;

      utterance.onend = () => {
        isSpeaking = false;
        resolve();
      };

      utterance.onerror = () => {
        isSpeaking = false;
        resolve();
      };

      window.speechSynthesis.speak(utterance);
    });
  } else {
    // Fallback for native - just log
    console.log("TTS:", text);
    return Promise.resolve();
  }
};

export const stopSpeaking = () => {
  if (typeof window !== "undefined" && "speechSynthesis" in window) {
    window.speechSynthesis.cancel();
  }
  isSpeaking = false;
};

export const getSpeakingStatus = () => isSpeaking;
