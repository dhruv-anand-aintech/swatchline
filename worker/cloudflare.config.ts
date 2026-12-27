import { defineConfig } from "cf/config";
import * as entrypoint from "./src/index.ts" with { type: "cf-worker" };

export default defineConfig({
  worker: {
    name: "swatchline",
    compatibilityDate: "2026-12-07",
    domains: ["swatchline.ainorthstar.tech"],
    entrypoint,
    assets: {},
  },
});
