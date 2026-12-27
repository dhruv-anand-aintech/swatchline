import { exports } from "cloudflare:workers";
import { expect, it } from "vite-plus/test";

it("returns 404 for a missing asset", async () => {
  const response = await exports.default.fetch("https://example.com/missing");
  expect(response.status).toBe(404);
});
