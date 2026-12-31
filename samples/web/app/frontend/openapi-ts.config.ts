import { defineConfig } from "@hey-api/openapi-ts";

// Types only. They come from the API itself, so the two sides cannot drift apart.
export default defineConfig({
  input: "./openapi.json",
  output: "src/lib/api",
  plugins: ["@hey-api/typescript"],
});
