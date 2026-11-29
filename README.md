# OpenVR Player

Private, static, mobile-first VR viewer for public, authorized media. The core has no runtime dependencies: it uses a WebGL full-screen ray shader (mathematically equivalent to looking out from the center of a textured sphere), HTML video decoding and quaternion motion. No media conversion or upload. The optional HLS.js and dash.js bundles are built into the deployed site, not fetched from a third-party script CDN at viewing time.

## Deploy to GitHub Pages (recommended)

1. Create a public GitHub repository named `openvr-player`, with default branch `main`.
2. Extract the ZIP. Upload the **contents** of the `openvr-player` folder, including the hidden `.github` folder, to that repository. The simplest reliable way to preserve hidden files is Git or GitHub Desktop. With Git installed:

   ```sh
   cd openvr-player
   git init -b main
   git add .
   git commit -m "Initial OpenVR Player"
   git remote add origin https://github.com/YOUR-USERNAME/openvr-player.git
   git push -u origin main
   ```

3. In GitHub, open Settings → Pages → Build and deployment → Source → **GitHub Actions**. Then open Actions → Deploy OpenVR Player → Run workflow (if it has not already started). The workflow installs pinned streaming dependencies, runs tests, builds `dist/`, and deploys it. No secrets are needed for Pages.
4. Open `https://YOUR-USERNAME.github.io/openvr-player/`. Select **Try VR demo** first.

The included `dist/` is a dependency-free static build (MP4/WebM where supported, native HLS, demo, local files, extraction). It does **not** contain HLS.js or dash.js because npm registry access was blocked in the creation environment. The Actions workflow installs and verifies both bundles. A lockfile was not generated offline; exact top-level versions are pinned. On a networked machine, `npm install` creates the lockfile; commit it for reproducibility. For a no-Actions alternative, copy `dist/` contents into a separate Pages branch root and publish that branch; the JS-streaming formats will not work unless you first build with installed dependencies.

## iPhone installation and viewing

Open the deployed HTTPS URL in Safari. Tap Share → Add to Home Screen (in newer iOS, enable Open as Web App if shown) → Add. Launch the new icon. Select a video or demo. Tap Motion and Allow on the permission dialog. Hold the phone facing the direction you want, then tap Center. Rotate the phone sideways if desired. Drag works without sensors; pinch zooms. The viewer always fills the available viewport. The expand icon attempts container fullscreen, and falls back to a controls-hidden viewport; Safari browser chrome cannot be forcibly removed. The installed standalone app is the preferred iPhone experience. Native video fullscreen is intentionally never requested.

## Sources and formats

- Direct MP4/M4V/WebM/MOV/OGV or extensionless direct URL, subject to device codecs. Local videos use a temporary object URL.
- HLS: Safari native HLS first (adaptive, no explicit rendition API). Turn off Prefer native HLS in Settings to try HLS.js on compatible MSE/MMS browsers. HLS.js provides rendition choices. DASH uses dash.js and needs compatible MediaSource. All media resources must allow anonymous CORS if cross-origin, including manifests, segments and keys. No DRM license logic.
- Automatic extraction reads CORS-readable pages and shallow iframe metadata, video/source tags, Open Graph, JSON-LD, embedded JSON, and quoted known media URLs including escaped URLs. It never executes third-party scripts, logs in, reads cookies or runs a headless browser. URL query strings are retained. Source ranking prefers non-previews and higher declared resolution, with basic playback capability filtering. Selection is in Settings → Source. Actual quality remains device/network dependent.
- If no metadata is readable, use a direct URL, explicitly select its type, use the manual HTML/JSON dialog with original base URL, or choose a local file. Official embeds should be opened in their own official player; the independent viewer cannot read their protected frames.
- Projection options: flat, 180°/360° equirectangular mono, SBS/TB with left/right eye, and centered circular equidistant 180° fisheye (mono/SBS/TB). Arbitrary lens models, dual-fisheye stitching, cubemaps, custom mesh/VR180 calibration metadata and spatial video formats are not supported. Metadata and filenames are hints; unknown 2:1 video defaults provisionally to 360°, others flat, with a visible unconfirmed label. Aspect ratio does not establish VR geometry. Switch manually as needed.
- Motion permission is requested in the tap handler, sensor orientation is compensated for screen rotation, and relative rotation is smoothed. Recenter handles drift. Device implementations may vary. Touch remains available. Settings include FOV, resolution, speed, volume where supported, axis inversion, calibration, smoothing and sensitivity. The renderer uploads only new video frames and reduces render resolution at low frame rates. Original media resolution remains unchanged. High-resolution playback depends on the decoder and GPU texture size.

## Optional extraction Worker

The Worker only retrieves permitted static public metadata. It is not a media proxy and does not solve media CORS. Configure it only for domains whose public content you are authorized to fetch, and that you trust to resolve publicly. It does not forward credentials, cookies, referrers or arbitrary user headers. It does not store media or viewing history. Origin checks are not authentication: a separate token is required. Use a strong random token.

1. Install Node.js 22 or newer and sign in to Cloudflare with a free account.
2. From the repository root run:

   ```sh
   cp worker/wrangler.example.toml worker/wrangler.toml
   ```

3. Edit `worker/wrangler.toml`: replace `ALLOWED_ORIGINS` with `https://YOUR-USERNAME.github.io` (origin only, no path). Set `ALLOWED_HOSTS` to a comma-separated list of exact, trusted public hostnames you are authorized to extract, including permitted iframe/redirect hosts. No wildcards. Do not allow domains with user-controlled DNS. Change the rate-limit namespace ID if you already use it in this account.
4. From repository root:

   ```sh
   npx wrangler login
   npx wrangler secret put ACCESS_TOKEN --config worker/wrangler.toml
   npx wrangler deploy --config worker/wrangler.toml
   ```

   Enter a long random token when prompted. Store it privately; do not commit it. The Worker requires a rate-limit binding and fails closed if missing. It accepts only POST `/extract` with JSON, exact configured origins, token and HTTPS allowlisted targets; IP literals, local/internal names, nondefault ports, credentials and unauthorized redirect destinations are rejected. It caps response bytes, request body, redirects, total requests and wall time. The allowlist is a DNS trust boundary: this is not a DNS-pinning resolver and must not be configured with arbitrary/untrusted domains. Cloudflare rate limiting is per location and approximate, not an absolute global quota. Verify your plan's quotas and monitor usage. No open media relay is included, by design.
5. Copy the deployed `https://…workers.dev` URL to OpenVR Settings → Extraction Worker URL. Enter your token in the session-only token field. Paste a page URL on the home screen. The app tries direct extraction first; only on failure does it send the URL to this Worker. The token must be entered again after reloading. The Worker URL is saved locally; viewing history and tokens are not. Cloudflare itself may process request metadata; use only your own trusted Worker.

## Local development

```sh
npm install
npm test
npm run build -- --require-streaming
npm run serve
```

Browse `http://localhost:8080/` on the same machine (localhost is treated as secure). Use HTTPS for phone testing. `npm run build` without installed optional dependencies builds the core and reports the missing libraries. The build copies only static app assets, generates a content-hashed service worker and precaches only app files. It never caches video/manifest requests or arbitrary URLs. Delete saved settings in Settings. No analytics or advertising.

## Architecture

`site/js/renderer.js`: WebGL ray projection, stereo UVs, texture upload, context recovery, pattern demo. `math.js` / `motion.js`: quaternion and input math. `media.js`: native/HLS/DASH engines. `extract.js`: shared non-executing parser and extensible `registerAdapter({match(url),extract(html,base,add)})` hook. Register adapters in an imported module on both frontend and Worker as needed. `discovery.js`: browser extraction and optional Worker client. `app.js`: controls and state. `worker/index.js`: restricted metadata endpoint. `scripts/build.mjs`: static production build and hashed PWA cache. `tests/`: reproducible unit and browser smoke checks.

## Validation status

See `TESTING.md` for actual test results and unverified cases. The browser smoke script needs Python Playwright, Chromium and ffmpeg. It was attempted but managed Chromium blocked local navigation; it is supplied for running on an ordinary development machine. No physical iPhone, Safari, Android or Cloudflare deployment was available. Live playback, native HLS texture upload, MSE playback, device rotation, PWA installation and actual browser rendering remain unverified in this environment. This is a usable implementation candidate, not a guarantee of universal site compatibility.

## Reference documentation

- Three.js VideoTexture and renderer: https://threejs.org/docs/pages/VideoTexture.html ; https://threejs.org/docs/pages/WebGLRenderer.html (reviewed; core uses direct WebGL instead to avoid a package dependency).
- WebKit inline video: https://webkit.org/blog/6784/ ; Home Screen web apps: https://webkit.org/blog/13878/
- Device orientation: https://developer.mozilla.org/en-US/docs/Web/API/DeviceOrientationEvent/requestPermission_static ; fullscreen: https://developer.mozilla.org/en-US/docs/Web/API/Fullscreen_API
- HLS.js: https://github.com/video-dev/hls.js ; DASH: https://dashif.org/dash.js/ ; quality API: https://dashif.org/dash.js/pages/usage/abr/manual-quality-selection.html
- GitHub Pages: https://docs.github.com/en/pages/getting-started-with-github-pages/using-custom-workflows-with-github-pages
- Cloudflare Worker request / rate limits: https://developers.cloudflare.com/workers/runtime-apis/request/ ; https://developers.cloudflare.com/workers/runtime-apis/bindings/rate-limit/
- PWA install/offline: https://developer.mozilla.org/en-US/docs/Web/Progressive_web_apps/Guides/Making_PWAs_installable

MIT license for original code. Optional streaming packages carry their own upstream license terms; the build copies package license files where available.
