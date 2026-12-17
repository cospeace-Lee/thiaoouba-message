// Copies the static site into dist/ (same file list as the GitHub Actions workflow).
import { cpSync, existsSync, mkdirSync, rmSync, statSync } from "node:fs";

const files = ["index.html", "guide.html", "meditation-purpose.html", "feelings-and-mind.html", "information-and-mind.html", "fear-and-control.html", "crowd-and-self.html", "imagine-and-act.html", "inner-temple.html", "small-kindness.html", "body-and-self.html", "nature-and-me.html", "privacy.html", "ads.txt", "robots.txt", "sitemap.xml"];

rmSync("dist", { recursive: true, force: true });
mkdirSync("dist");
for (const file of files) {
  if (!existsSync(file) || statSync(file).size === 0) throw new Error(`Missing or empty: ${file}`);
  cpSync(file, `dist/${file}`);
}
cpSync("images", "dist/images", { recursive: true });
console.log("Built dist/");
