# Validation report

Environment: Node 22.16.0, Linux, 2026-11-29.

- `npm test`: 12 tests passed, covering HTML/JSON extraction, signed relative/escaped URLs, ranking, malformed URLs, redaction, stereo UVs, projection center and boundaries, simulated sensor quaternion recentering, bounded responses, Worker URL allowlisting, redirect validation, fixture extraction, token/origin/rate limiting, PWA manifest and relative asset paths, simulated permission-denial and touch fallback.
- `node --check` on all frontend and Worker JS modules: passed.
- `npm run build`: passed, producing dependency-free `dist/` with hashed static-only service worker and relative paths. Optional HLS.js and dash.js files not installed: npm DNS lookup returned EAI_AGAIN. CI is configured to fail if either streaming library is missing. Package installation and the CI deployment itself were not run.
- `ffmpeg` generated an H.264 MP4 fixture successfully for browser tests.
- Browser smoke test: attempted with installed Playwright/Chromium, but managed Chromium returned `net::ERR_BLOCKED_BY_ADMINISTRATOR` for the local HTTP server. No browser assertions completed. The script is included for external verification. No policy was changed.
- Not tested: physical iPhone/Safari/Android, actual WebGL rendering and native video playback, HLS/DASH playback, touch/gyro permissions, native fullscreen, installed PWA behavior, production Worker deployment, or real third-party pages. No claims of actual playback verification are made.
