---
name: react-native-best-practices
description: "React Native performance work: enforce with the React Native ESLint config and profile on a release build"
lint-targets: @react-native/eslint-config, eslint-plugin-react-hooks, eslint-config-expo
---

# React Native Best Practices

Enforce with tools, not prose:
- `@react-native/eslint-config` plus `eslint-plugin-react-hooks`; run `tsc --noEmit`. In Expo projects use `npx expo lint` (`eslint-config-expo`).
- Profile on a release build, never a dev build: React DevTools Profiler for re-renders, Hermes sampling profiler for JS time, Xcode Instruments and Android Studio Profiler for native.

Judgment the linter cannot catch:
- Lists: use FlashList or tuned FlatList (`keyExtractor`, stable item components); avoid inline objects and closures in item props.
- Animate on the UI thread (Reanimated worklets), not through React state.
- Startup: defer non-critical work past first render, check bundle size with a bundle visualizer, avoid large JSON and barrel imports.
- Memory: remove listeners and timers in effect cleanup; verify with a heap snapshot.
