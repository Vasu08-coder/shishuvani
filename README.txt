SHISHUVAANI PWA - how to publish on shishuvani.cv and make the APK

1) HOST (free, HTTPS is required for the microphone)
   - Upload this whole folder to Cloudflare Pages / Netlify / GitHub Pages.
   - Add custom domain shishuvani.cv in that service and point the DNS records it shows.
   - Open https://shishuvani.cv on an Android phone in Chrome. Wait 5 seconds, then
     turn on airplane mode and reload: the app must still open (that proves offline works).

2) INSTALL FROM CHROME (no APK needed)
   - Chrome menu > "Install app" (or tap the yellow Install button inside the app).

3) REAL APK FILE
   - Go to pwabuilder.com, enter https://shishuvani.cv, choose Android, download the package.
   - It gives a signed .apk for sharing/testing and an .aab for Play Store, plus the SHA-256 fingerprint.
   - Put that fingerprint in .well-known/assetlinks.json (template included), upload it so it opens at
     https://shishuvani.cv/.well-known/assetlinks.json. Without this the APK shows a browser address bar.
   - Install the APK on a phone: Settings > allow install from this source.

4) EVERY TIME YOU CHANGE index.html or i18n.js, change V='shishuvani-v1' in sw.js to v2, v3...
   so phones download the new version.
