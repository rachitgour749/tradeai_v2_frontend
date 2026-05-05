import { resolve } from 'path'
import { defineConfig, externalizeDepsPlugin } from 'electron-vite'
import react from '@vitejs/plugin-react'

export default defineConfig({
  main: {
    plugins: [externalizeDepsPlugin()],
    resolve: {
      alias: {
        '@services': resolve(__dirname, 'services'),
        '@shared': resolve(__dirname, 'shared'),
        '@websocket': resolve(__dirname, 'websocket'),
        '@environments': resolve(__dirname, 'environments'),
      }
    },
    build: {
      outDir: 'dist/main',
      lib: {
        entry: resolve(__dirname, 'src/main/background.js'),
        formats: ['cjs']
      },
      rollupOptions: {
        external: ['electron', 'unzipper', '@aws-sdk/client-s3'],
        output: {
          entryFileNames: '[name].js'
        }
      }
    }
  },
  preload: {
    plugins: [externalizeDepsPlugin()],
    build: {
      outDir: 'dist/preload',
      lib: {
        entry: resolve(__dirname, 'src/preload/index.js'),
        formats: ['cjs']
      },
      rollupOptions: {
        output: {
          entryFileNames: '[name].js'
        }
      }
    }
  },
  renderer: {
    resolve: {
      alias: {
        '@renderer': resolve(__dirname, 'src/renderer'),
        '@services': resolve(__dirname, 'services'),
        '@shared': resolve(__dirname, 'shared'),
        '@websocket': resolve(__dirname, 'websocket'),
        'next/router': resolve(__dirname, 'src/renderer/helpers/useRouter.jsx'),
        'next/link': resolve(__dirname, 'src/renderer/helpers/Link.jsx'),
        'next/image': resolve(__dirname, 'src/renderer/helpers/Image.jsx'),
        'next/dynamic': resolve(__dirname, 'src/renderer/helpers/dynamic.jsx'),
        'next/head': resolve(__dirname, 'src/renderer/helpers/Head.jsx'),
        'path': resolve(__dirname, 'src/renderer/helpers/path-shim.js'),
        'electron': resolve(__dirname, 'src/renderer/helpers/electron-shim.js'),
        'fs': resolve(__dirname, 'src/renderer/helpers/fs-shim.js'),
        'child_process': resolve(__dirname, 'src/renderer/helpers/child_process-shim.js'),
        'crypto': resolve(__dirname, 'src/renderer/helpers/crypto-shim.js'),
        'os': resolve(__dirname, 'src/renderer/helpers/os-shim.js'),
        'react-toastify': resolve(__dirname, 'src/renderer/helpers/react-toastify-shim.js'),
        'util': resolve(__dirname, 'src/renderer/helpers/util-shim.js'),
        'stream': resolve(__dirname, 'src/renderer/helpers/stream-shim.js'),
        'events': resolve(__dirname, 'src/renderer/helpers/events-shim.js'),
        'url': resolve(__dirname, 'src/renderer/helpers/url-shim.js'),
        'electron-store': resolve(__dirname, 'src/renderer/helpers/electron-store-shim.js'),
        '@environments': resolve(__dirname, 'environments'),
      }
    },
    define: {
      'process.env': {},
      'global': 'window',
    },
    plugins: [react()],
    root: 'src/renderer',
    optimizeDeps: {
      exclude: ['electron', 'path', 'fs', 'crypto', 'child_process', 'os', 'util', 'stream', 'events', 'url']
    },
    build: {
      outDir: 'dist/renderer',
      rollupOptions: {
        external: ['zlib', 'http', 'https'],
        input: {
          index: resolve(__dirname, 'src/renderer/index.html')
        }
      }
    }
  }
})
