---
name: vercel-react-native-skills
description: "React Native and Expo app work: enforce with Expo/React Native ESLint config, use judgment bullets for performance"
lint-targets: eslint-config-expo, @react-native/eslint-config, eslint-plugin-react-hooks
---

# Vercel React Native Skills

Enforce with tools, not prose:
- `npx expo lint` (`eslint-config-expo`) or `@react-native/eslint-config`, with `eslint-plugin-react-hooks`. Run `tsc --noEmit` and `npx expo-doctor`.

Judgment the linter cannot catch:
- Use FlashList for long lists, `expo-image` for images, Reanimated for animation, and native navigation primitives.
- Keep render paths cheap: stable callbacks and references for list items, no work in render.
- Test on a real device with a release build before claiming a performance fix.
