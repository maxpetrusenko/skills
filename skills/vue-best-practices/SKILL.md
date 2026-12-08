---
name: vue-best-practices
description: "Vue 3 and Nuxt code: enforce with eslint-plugin-vue and vue-tsc, then apply the judgment bullets"
lint-targets: eslint-plugin-vue, @vue/eslint-config-typescript, vue-tsc
---

# Vue Best Practices

Enforce with tools, not prose:
- `eslint-plugin-vue` with the `flat/recommended` config and `@vue/eslint-config-typescript`; run `vue-tsc --noEmit` and `vite build`.
- Use `<script setup lang="ts">` with typed `defineProps`, `defineEmits` and `defineModel`; the compiler and `vue-tsc` check them.

Judgment the linter cannot catch:
- Composition API with small composables; keep reactive state minimal and derive the rest with `computed`.
- Pinia for shared state, props down and events up for the rest; do not mutate props.
- Use `shallowRef` for large objects, `v-memo` and virtual lists only after profiling.
- Check the Vue docs for the installed version before using an API from memory.
