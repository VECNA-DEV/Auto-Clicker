# Manifest V3 Auto Clicker Extension

A vanilla JavaScript, dependency-free Chrome Extension that allows you to auto-click at 500 clicks/second simply by holding down the left mouse button. No complex UI or busy-looping—just hold to click!

## Features
- **Hold-to-Click:** Activates automatically when the left mouse button is held down. Stops instantly when released.
- **High Speed:** 500 clicks per second (2ms interval).
- **Graceful Degradation:** Fails silently on restricted pages or elements that throw errors. 
- **Tab Safety:** Automatically pauses when the tab loses focus to prevent runaway clicking.
- **Toggle Off:** A minimal, dark-themed popup UI to turn the extension off entirely.

## How to Install (Load Unpacked)
1. Download or clone this repository to a folder on your computer.
2. Open Google Chrome and go to `chrome://extensions/`.
3. Enable **Developer mode** using the toggle in the top-right corner.
4. Click the **Load unpacked** button in the top-left corner.
5. Select the folder containing these extension files.
6. The "Auto Clicker" extension should now appear in your list of extensions.

## How to Use
1. Pin the extension to your toolbar for easy access.
2. Click the extension icon to open the popup UI. Ensure the toggle is switched to **ON**.
3. Navigate to a standard webpage (e.g. a clicker game like Cookie Clicker).
4. **Hold down the left mouse button** to start auto-clicking.
5. **Release** to stop.

## Known Limitations
- `isTrusted=false`: Browsers flag synthetic events (clicks fired by JavaScript) as untrusted. Most basic websites and games accept untrusted clicks, but strictly protected environments or advanced bot-detection systems may block them.
- **Restricted Pages:** By design, this extension will not run on `chrome://` pages, the Chrome Web Store, extension pages, or PDF viewers.
- **Cross-Origin Elements:** Fails gracefully (silently skips) if hovering over cross-origin `iframe` elements without permission.
