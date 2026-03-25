import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'
import path from 'path'

/**
 * Library build config for @trinity/a2ui.
 *
 * Builds A2UI components into a consumable ESM bundle for Archon.
 * Externalizes React, framer-motion, and lucide-react as peer deps.
 *
 * Usage: vite build --config vite.lib.config.ts
 */
export default defineConfig({
  plugins: [react()],
  resolve: {
    alias: {
      "@": path.resolve(__dirname, "./src"),
    },
  },
  build: {
    lib: {
      entry: path.resolve(__dirname, 'src/components/A2UI/index.ts'),
      name: 'TrinityA2UI',
      formats: ['es'],
      fileName: 'a2ui',
    },
    rollupOptions: {
      external: [
        'react',
        'react-dom',
        'react/jsx-runtime',
        'framer-motion',
        'lucide-react',
      ],
      output: {
        globals: {
          react: 'React',
          'react-dom': 'ReactDOM',
        },
      },
    },
    outDir: 'dist',
    sourcemap: true,
  },
})
