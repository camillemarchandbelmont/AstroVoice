/**
 * Language detection utility for AstroVoice frontend.
 *
 * Detects the user's preferred language from navigator.language,
 * normalizes it to fr/en/es, and provides helpers for language-aware text.
 */

export type AppLanguage = "fr" | "en" | "es";

/** Map of language prefixes to normalized AppLanguage codes. */
const LANGUAGE_MAP: Record<string, AppLanguage> = {
  fr: "fr",
  en: "en",
  es: "es",
  // Common regional variants
  "fr-FR": "fr",
  "fr-BE": "fr",
  "fr-CH": "fr",
  "fr-CA": "fr",
  "en-US": "en",
  "en-GB": "en",
  "en-AU": "en",
  "en-CA": "en",
  "es-ES": "es",
  "es-MX": "es",
  "es-AR": "es",
  "es-CO": "es",
};

/**
 * Detect the user's preferred language from navigator.language.
 * Falls back to "fr" (French) as the default language.
 */
export function detectLanguage(): AppLanguage {
  if (typeof navigator === "undefined") return "fr";

  // Try full locale first (e.g., "fr-FR"), then prefix (e.g., "fr")
  const locale = navigator.language || "";
  if (LANGUAGE_MAP[locale]) return LANGUAGE_MAP[locale];

  const prefix = locale.split("-")[0].toLowerCase();
  if (LANGUAGE_MAP[prefix]) return LANGUAGE_MAP[prefix];

  return "fr"; // Default to French
}

/** Language-specific labels used in the UI. */
export const LANGUAGE_LABELS: Record<AppLanguage, Record<string, string>> = {
  fr: {
    placeholder: "Posez votre question à ASTRA...",
    send: "Envoyer",
    newSession: "Nouvelle session",
    confirmReset: "Confirmer ?",
    voiceStart: "Parler à ASTRA",
    voiceStop: "Arrêter la voix",
    listening: "ASTRA vous écoute...",
    speaking: "ASTRA parle...",
    toolCalling: "ASTRA consulte ses outils...",
    connecting: "Connexion...",
    ready: "Prêt",
    error: "Erreur",
    welcome: "Bienvenue chez ASTRA",
    welcomeSubtitle:
      "Je suis votre guide en astrologie et tarot. Posez-moi une question ou choisissez une consultation ci-dessous.",
    hint: "Entrée pour envoyer · Shift+Entrée pour un retour à la ligne",
    sessionRotating: "Reconnexion de la session...",
  },
  en: {
    placeholder: "Ask ASTRA a question...",
    send: "Send",
    newSession: "New session",
    confirmReset: "Confirm?",
    voiceStart: "Talk to ASTRA",
    voiceStop: "Stop voice",
    listening: "ASTRA is listening...",
    speaking: "ASTRA is speaking...",
    toolCalling: "ASTRA is consulting its tools...",
    connecting: "Connecting...",
    ready: "Ready",
    error: "Error",
    welcome: "Welcome to ASTRA",
    welcomeSubtitle:
      "I am your guide in astrology and tarot. Ask me a question or choose a consultation below.",
    hint: "Enter to send · Shift+Enter for a new line",
    sessionRotating: "Reconnecting session...",
  },
  es: {
    placeholder: "Haz una pregunta a ASTRA...",
    send: "Enviar",
    newSession: "Nueva sesión",
    confirmReset: "¿Confirmar?",
    voiceStart: "Hablar con ASTRA",
    voiceStop: "Detener voz",
    listening: "ASTRA te escucha...",
    speaking: "ASTRA está hablando...",
    toolCalling: "ASTRA consulta sus herramientas...",
    connecting: "Conectando...",
    ready: "Listo",
    error: "Error",
    welcome: "Bienvenido a ASTRA",
    welcomeSubtitle:
      "Soy tu guía en astrología y tarot. Hazme una pregunta o elige una consulta a continuación.",
    hint: "Intro para enviar · Shift+Intro para nueva línea",
    sessionRotating: "Reconectando sesión...",
  },
};

/** Get a UI label for the current language. */
export function t(lang: AppLanguage, key: string): string {
  return LANGUAGE_LABELS[lang]?.[key] ?? LANGUAGE_LABELS["fr"][key] ?? key;
}

/** Suggestion chips per language. */
export const SUGGESTIONS: Record<AppLanguage, Array<{ emoji: string; text: string }>> = {
  fr: [
    { emoji: "🌟", text: "Calcule mon thème natal" },
    { emoji: "🃏", text: "Tire-moi les cartes" },
    { emoji: "♈", text: "Mon horoscope de la semaine" },
    { emoji: "💕", text: "Tirage amour" },
    { emoji: "💼", text: "Guidance carrière" },
    { emoji: "🔮", text: "Que me réserve l'avenir ?" },
  ],
  en: [
    { emoji: "🌟", text: "Calculate my natal chart" },
    { emoji: "🃏", text: "Draw cards for me" },
    { emoji: "♈", text: "My weekly horoscope" },
    { emoji: "💕", text: "Love reading" },
    { emoji: "💼", text: "Career guidance" },
    { emoji: "🔮", text: "What does the future hold?" },
  ],
  es: [
    { emoji: "🌟", text: "Calcula mi carta natal" },
    { emoji: "🃏", text: "Tirar las cartas" },
    { emoji: "♈", text: "Mi horóscopo de la semana" },
    { emoji: "💕", text: "Tirada de amor" },
    { emoji: "💼", text: "Orientación laboral" },
    { emoji: "🔮", text: "¿Qué me depara el futuro?" },
  ],
};
