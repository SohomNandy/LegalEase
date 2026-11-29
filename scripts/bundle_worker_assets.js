const fs = require("fs");

const indexHtml = fs.readFileSync("app/static/index.html", "utf-8");
const stylesCss = fs.readFileSync("app/static/styles.css", "utf-8");
const appJs = fs.readFileSync("app/static/app.js", "utf-8");
const stringsJson = JSON.parse(fs.readFileSync("app/i18n/strings.json", "utf-8"));
const commandsJson = JSON.parse(fs.readFileSync("app/voice/commands.json", "utf-8"));

const output = `// Auto-generated static bundle for Cloudflare Workers
export const STATIC_INDEX_HTML = ${JSON.stringify(indexHtml)};
export const STATIC_STYLES_CSS = ${JSON.stringify(stylesCss)};
export const STATIC_APP_JS = ${JSON.stringify(appJs)};
export const STRINGS_DATA = ${JSON.stringify(stringsJson, null, 2)};
export const COMMANDS_DATA = ${JSON.stringify(commandsJson, null, 2)};
`;

fs.writeFileSync("worker/assets.js", output, "utf-8");
console.log("worker/assets.js generated cleanly.");
