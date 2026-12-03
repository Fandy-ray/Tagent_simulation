import type { NextConfig } from "next";

// Next.js dev server blocks cross-origin requests (including the HMR
// websocket) from any host not in this list, to guard against DNS
// rebinding. Set NEXT_ALLOWED_DEV_ORIGINS (comma-separated hostnames, no
// protocol/port) to access the dev server from a LAN IP or custom hostname.
const allowedDevOrigins = process.env.NEXT_ALLOWED_DEV_ORIGINS
  ? process.env.NEXT_ALLOWED_DEV_ORIGINS.split(",").map((s) => s.trim()).filter(Boolean)
  : undefined;

const nextConfig: NextConfig = {
  // Build a standalone server for npm start.
  output: "standalone",

  // 显式指定追踪根目录：不写的话 Next 会往上层目录找锁文件来猜（本机家目录里恰好有一个，
  // 构建时会警告），产物里 server.js 的位置也跟着不确定。
  outputFileTracingRoot: __dirname,

  ...(allowedDevOrigins && allowedDevOrigins.length > 0 ? { allowedDevOrigins } : {}),

  // Experimental features
  // Type assertion needed: proxyClientMaxBodySize is valid in Next.js 15 but types lag behind
  experimental: {
    // Allow larger uploads through the /api/* rewrite to basic-agent.
    proxyClientMaxBodySize: '100mb',
  } as NextConfig['experimental'],

  // Serve the browser's API requests through the same Next.js origin as the UI.
  async rewrites() {
    // Read the backend address when building the rewrite rules.
    const internalApiUrl = process.env.INTERNAL_API_URL || 'http://localhost:5055'

    console.log(`[Next.js Rewrites] Proxying /api/* to ${internalApiUrl}/api/*`)

    return [
      {
        source: '/api/:path*',
        destination: `${internalApiUrl}/api/:path*`,
      },
    ]
  },

  // 原版这里有一条 /settings/api-keys → /settings/models 的重定向；新版砍掉了模型/设置页，一并去掉。
};

export default nextConfig;
