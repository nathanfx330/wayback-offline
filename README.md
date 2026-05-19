# wayback-offline

A Python toolkit for reconstructing and preserving discontinued websites from the Internet Archive's Wayback Machine. 

Rather than attempting to restore full dynamic functionality, `wayback-offline` focuses on **visual and structural fidelity**. It downloads historical snapshots, cleans up injected archival wrappers, hunts down missing assets (images, CSS), and provides a stable offline environment suitable for documentary production, historical analysis, and long-form research.

## Features

- **Targeted Acquisition:** Automatically locates and bulk-downloads the closest historical snapshot to your target year.
- **Archive Normalization:** Surgically removes Wayback Machine injected toolbars, tracking scripts, and `iframe` wrappers.
- **Deep Asset Fetching:** Parses retro HTML (including standard `<img>` tags, image inputs, and 1990s table background attributes) to find missing assets, requests the raw files from the archive, and rewires the HTML for local offline viewing.
- **Documentary Rendering:** Uses headless Chromium to generate instant, high-resolution (1080p width), full-page PNG screenshots of the localized sites, bypassing network timeouts caused by dead external links.

## Prerequisites

This toolkit requires Python 3 and relies heavily on [Playwright](https://playwright.dev/python/) for headless rendering, as well as `waybackpack` and `waybackpy` for interacting with the CDX API. 

Using Conda to manage the environment is highly recommended. An `environment.yml` file is provided for easy setup.

## Installation

1. **Clone the repository:**
   ```bash
   git clone https://github.com/YOUR_USERNAME/wayback-offline.git
   cd wayback-offline
   ```

2. **Create and activate the Conda environment:**
   ```bash
   conda env create -f environment.yml
   conda activate wayback-offline
   ```

3. **Install the Playwright Chromium browser (Required for Step 4 Rendering):**
   ```bash
   playwright install chromium
   ```

## Usage

Run the main interactive menu:

```bash
python main.py
```

### The Pipeline Menu

1. **Download a Website Snapshot:** Prompts for a URL and a year. Finds the closest mid-year snapshot, follows redirects, and downloads the raw HTML into a local `archives/` folder.
2. **Normalize an Offline Archive:** Scans your downloaded HTML files, strips out the Wayback Machine's injected UI banners, and reverts Archive.org links back to relative local links.
3. **Fetch Missing Assets (Images & CSS):** Scans the cleaned HTML for missing images and stylesheets. Queries the Wayback Machine for the exact raw asset (`id_` modifier), downloads it locally, and rewires the HTML to point to the new local asset.
4. **Render an Offline Archive to PNGs:** Loads the localized, offline HTML in a headless browser with a strict network interceptor (to prevent hanging on dead 2005 ad-servers) and takes a full-page PNG screenshot saved to an `_renders/` directory.
5. **Run Full Pipeline:** Runs Steps 1 through 4 sequentially without interruption.

## Notes & Limitations

* **Rate Limiting:** The Internet Archive heavily rate-limits automated requests. If you encounter a CDX API error, wait 5-15 minutes before trying to download a new site. The script includes automatic retries and user-agent spoofing to minimize blocking.
* **JavaScript:** JavaScript-heavy web applications (Web 2.0+) may not function offline or render perfectly, as the tool prioritizes static visual reconstruction over dynamic functionality.
* **Deep CSS Assets:** Currently, the asset fetcher parses HTML tags to find missing images. It does not actively parse inside `.css` files to find missing `url(background.gif)` elements (Yet).

## Disclaimer

This project is not affiliated with the Internet Archive. Please use this tool responsibly and respect the Archive's servers and rate limits.

## License

This project is licensed under the MIT License
Copyright (c) 2026 Nathaniel Westveer

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.