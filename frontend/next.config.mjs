const nextConfig = {
  poweredByHeader: false,
  agentRules: false,
  output: "standalone",
  async headers() {
    return [{ source: "/admin/:path*", headers: [{ key: "Cache-Control", value: "private, no-store" }] }];
  },
  ...(process.env.CINENEST_BUILD_CPUS === "2" ? { experimental: { cpus: 2 } } : {}),
  ...(process.env.CINENEST_BUILD_ID ? { generateBuildId: async () => process.env.CINENEST_BUILD_ID } : {}),
};
export default nextConfig;
