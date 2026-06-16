/**
 * i18n.ts — Lightweight UI translations for English, Hindi, Gujarati, Telugu.
 * No external library needed; a simple dictionary keeps the bundle small
 * and works fully offline.
 */
import type { Language } from '@/types/child';

type Dict = Record<string, string>;

const en: Dict = {
  appName: 'AI Reading Tutor',
  home: 'Home',
  read: 'Read',
  practice: 'Practice',
  lessons: 'Lessons',
  vocabulary: 'My Words',
  rewards: 'Rewards',
  dashboard: 'Parent Dashboard',
  logout: 'Log out',
  switchChild: 'Switch child',
  startReading: 'Start Reading!',
  readAloud: 'Read to me',
  stopReading: 'Stop',
  translateTo: 'Translate to',
  uploadImage: 'Upload a picture',
  useCamera: 'Use camera',
  typeText: 'Type text',
  pasteText: 'Paste text',
  dailyLesson: "Today's Lesson",
  streak: 'day streak',
  level: 'Level',
  xp: 'XP',
  tryAgain: 'Try Again',
  greatJob: 'Great job!',
  tapWordHint: 'Tap any word to learn what it means!',
  recording: 'Listening... read the text out loud!',
  startRecording: 'Start Reading',
  stopRecording: "I'm Done!",
  checking: 'Checking your reading...',
  saveWord: 'Save word',
  loading: 'Loading...',
};

const hi: Dict = {
  appName: 'एआई पठन शिक्षक',
  home: 'होम',
  read: 'पढ़ें',
  practice: 'अभ्यास',
  lessons: 'पाठ',
  vocabulary: 'मेरे शब्द',
  rewards: 'इनाम',
  dashboard: 'अभिभावक डैशबोर्ड',
  logout: 'लॉग आउट',
  switchChild: 'बच्चा बदलें',
  startReading: 'पढ़ना शुरू करें!',
  readAloud: 'मुझे पढ़कर सुनाओ',
  stopReading: 'रोकें',
  translateTo: 'अनुवाद करें',
  uploadImage: 'चित्र अपलोड करें',
  useCamera: 'कैमरा इस्तेमाल करें',
  typeText: 'टेक्स्ट लिखें',
  pasteText: 'टेक्स्ट चिपकाएँ',
  dailyLesson: 'आज का पाठ',
  streak: 'दिन की लड़ी',
  level: 'स्तर',
  xp: 'अंक',
  tryAgain: 'फिर कोशिश करें',
  greatJob: 'शाबाश!',
  tapWordHint: 'किसी भी शब्द पर टैप करके उसका मतलब जानें!',
  recording: 'सुन रहे हैं... ज़ोर से पढ़ें!',
  startRecording: 'पढ़ना शुरू करें',
  stopRecording: 'हो गया!',
  checking: 'आपका पठन जाँच रहे हैं...',
  saveWord: 'शब्द सहेजें',
  loading: 'लोड हो रहा है...',
};

const gu: Dict = {
  appName: 'એઆઈ વાંચન શિક્ષક',
  home: 'હોમ',
  read: 'વાંચો',
  practice: 'અભ્યાસ',
  lessons: 'પાઠ',
  vocabulary: 'મારા શબ્દો',
  rewards: 'ઇનામ',
  dashboard: 'વાલી ડેશબોર્ડ',
  logout: 'લૉગ આઉટ',
  switchChild: 'બાળક બદલો',
  startReading: 'વાંચવાનું શરૂ કરો!',
  readAloud: 'મને વાંચી સંભળાવો',
  stopReading: 'રોકો',
  translateTo: 'અનુવાદ કરો',
  uploadImage: 'ચિત્ર અપલોડ કરો',
  useCamera: 'કૅમેરા વાપરો',
  typeText: 'લખાણ લખો',
  pasteText: 'લખાણ પેસ્ટ કરો',
  dailyLesson: 'આજનો પાઠ',
  streak: 'દિવસની હારમાળા',
  level: 'સ્તર',
  xp: 'પોઈન્ટ',
  tryAgain: 'ફરી પ્રયત્ન કરો',
  greatJob: 'શાબાશ!',
  tapWordHint: 'કોઈપણ શબ્દ પર ટૅપ કરી તેનો અર્થ જાણો!',
  recording: 'સાંભળી રહ્યા છીએ... મોટેથી વાંચો!',
  startRecording: 'વાંચવાનું શરૂ કરો',
  stopRecording: 'થઈ ગયું!',
  checking: 'તમારું વાંચન તપાસી રહ્યા છીએ...',
  saveWord: 'શબ્દ સાચવો',
  loading: 'લોડ થઈ રહ્યું છે...',
};

const te: Dict = {
  appName: 'ఏఐ చదువు గురువు',
  home: 'హోమ్',
  read: 'చదవండి',
  practice: 'సాధన',
  lessons: 'పాఠాలు',
  vocabulary: 'నా పదాలు',
  rewards: 'బహుమతులు',
  dashboard: 'తల్లిదండ్రుల డాష్‌బోర్డ్',
  logout: 'లాగ్ అవుట్',
  switchChild: 'పిల్లవాడిని మార్చండి',
  startReading: 'చదవడం మొదలుపెట్టండి!',
  readAloud: 'నాకు చదివి వినిపించు',
  stopReading: 'ఆపు',
  translateTo: 'అనువదించు',
  uploadImage: 'చిత్రం అప్‌లోడ్ చేయండి',
  useCamera: 'కెమెరా వాడండి',
  typeText: 'వచనం టైప్ చేయండి',
  pasteText: 'వచనం పేస్ట్ చేయండి',
  dailyLesson: 'నేటి పాఠం',
  streak: 'రోజుల వరుస',
  level: 'స్థాయి',
  xp: 'పాయింట్లు',
  tryAgain: 'మళ్ళీ ప్రయత్నించు',
  greatJob: 'భలే!',
  tapWordHint: 'ఏ పదంపైనైనా నొక్కి దాని అర్థం తెలుసుకోండి!',
  recording: 'వింటున్నాం... గట్టిగా చదవండి!',
  startRecording: 'చదవడం మొదలుపెట్టు',
  stopRecording: 'అయిపోయింది!',
  checking: 'మీ చదువు తనిఖీ చేస్తున్నాం...',
  saveWord: 'పదం దాచు',
  loading: 'లోడ్ అవుతోంది...',
};

const dictionaries: Record<Language, Dict> = { en, hi, gu, te };

/** Translate a UI key. Falls back to English, then the key itself. */
export function t(key: string, lang: Language = 'en'): string {
  return dictionaries[lang]?.[key] ?? en[key] ?? key;
}

/** Font class for rendering text in a given language. */
export function fontClass(lang: string): string {
  switch (lang) {
    case 'hi': return 'font-hindi';
    case 'gu': return 'font-gujarati';
    case 'te': return 'font-telugu';
    default: return '';
  }
}

/** BCP-47 locale for browser SpeechSynthesis. */
export function speechLocale(lang: string): string {
  switch (lang) {
    case 'hi': return 'hi-IN';
    case 'gu': return 'gu-IN';
    case 'te': return 'te-IN';
    default: return 'en-US';
  }
}
