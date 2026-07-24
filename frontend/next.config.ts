import type { NextConfig } from "next";

const nextConfig: NextConfig = {
  output: "export",
  images: {
    unoptimized: true,
  },
};

if (process.env.NODE_ENV === "development") {
  const apiPort = process.env.API_PORT ?? "8000";
  nextConfig.rewrites = async () => [
    {
      source: "/api/:path*",
      destination: `http://127.0.0.1:${apiPort}/api/:path*`,
    },
  ];
}

export default nextConfig;
