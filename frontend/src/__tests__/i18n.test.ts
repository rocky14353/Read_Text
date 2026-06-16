/**
 * __tests__/i18n.test.ts — Unit tests for the i18n helper.
 */
import { describe, expect, it } from 'vitest';
import { fontClass, speechLocale, t } from '@/i18n';

describe('t()', () => {
  it('returns English strings by default', () => {
    expect(t('home')).toBe('Home');
  });

  it('returns Hindi strings', () => {
    expect(t('home', 'hi')).toBe('होम');
  });

  it('returns Gujarati strings', () => {
    expect(t('read', 'gu')).toBe('વાંચો');
  });

  it('returns Telugu strings', () => {
    expect(t('practice', 'te')).toBe('సాధన');
  });

  it('falls back to English for missing keys', () => {
    expect(t('appName', 'hi')).not.toBe('');
  });

  it('falls back to the key itself when unknown', () => {
    expect(t('not_a_real_key')).toBe('not_a_real_key');
  });
});

describe('fontClass()', () => {
  it('maps languages to font classes', () => {
    expect(fontClass('hi')).toBe('font-hindi');
    expect(fontClass('gu')).toBe('font-gujarati');
    expect(fontClass('te')).toBe('font-telugu');
    expect(fontClass('en')).toBe('');
  });
});

describe('speechLocale()', () => {
  it('maps languages to BCP-47 locales', () => {
    expect(speechLocale('hi')).toBe('hi-IN');
    expect(speechLocale('te')).toBe('te-IN');
    expect(speechLocale('gu')).toBe('gu-IN');
    expect(speechLocale('en')).toBe('en-US');
  });
});
