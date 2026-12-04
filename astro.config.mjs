// @ts-check
import { defineConfig } from "astro/config";

export default defineConfig({
  site: "https://daze.su",
  output: "static",
  build: { format: "directory" },
  trailingSlash: "ignore",
});
