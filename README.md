# DevTools2 for KettuCord

**Version 3.0.0** · iOS · BSD-3-Clause · by masonstudios

DevTools2 is an unofficial custom Kettu bundle that adds a searchable developer-link catalog, experiment utilities, a Metro module explorer and runtime diagnostics to Discord's existing floating DevTools menu. It is not a standalone IPA or a separate Kettu settings page.

[Project website](https://masonstudios.github.io/devtools2/) · [GitHub repository](https://github.com/masonstudios/DevTools2) · [Get KettuCord](https://github.com/C0C0B01/Kettu) · [Report an issue](https://github.com/masonstudios/DevTools2/issues)

## Installation on iOS

1. Visit the **[main KettuCord GitHub page](https://github.com/C0C0B01/Kettu)** and follow its iOS installation instructions to obtain and install a compatible Kettu IPA using your preferred sideloading method.
2. Launch KettuCord. Open Discord **Settings → Kettu → Developer**.
3. Enable **Load from custom URL**. Copy the versioned bundle URL from the [DevTools2 website](https://masonstudios.github.io/devtools2/). The intended URL is:

   ```text
   https://masonstudios.github.io/DevTools2/kettu-v3.0.0.js
   ```

   The GitHub Pages path is case-sensitive. If your deployed site uses `/devtools2/` instead, use that exact path. The website's copy button uses the page's actual address. The URL must serve the JavaScript file, not an HTML page or a 404 error.
4. Fully close and reopen KettuCord using the iOS app switcher.
5. Open the floating **DevTools** button (hammer and wrench). If it is hidden, enable the available **Show DevTools** or staff/developer tools setting in Kettu's settings. The exact label and location depend on the client build.
6. Choose **DevTools2**. If necessary, close and reopen the DevTools menu after startup.
7. Confirm that the first section says **DevTools2 v3.0.0** and shows the archived experiment count. The **Dev Links Catalog** should appear near the top of the screen.

You do not need a Mac, Bun, or a local server running after the compatible bundle has been published. Internet access may be needed when Kettu loads it. Only load JavaScript from publishers you trust.

### Why are there two JavaScript files?

| File | Purpose |
| --- | --- |
| `kettu.js` | General bundle filename |
| `kettu-v3.0.0.js` | Identical versioned copy, recommended for v3 installation to reduce stale-cache problems |

You only enter **one** URL into Kettu. The versioned filename helps avoid reusing a cached older bundle; it is not a second component you must install.

## Using DevTools2

### Dev Links Catalog

- **Dev Links — Browse All:** Reset search and filters and return to the beginning of the catalog.
- **Search Dev Links:** Search experiment names, IDs and URLs. Leave the query blank to clear it.
- **Filter:** Choose All, Experiments, Playgrounds, Local or Saved.
- **Saved Links:** Browse links bookmarked during the current screen session. Saved links are not permanent storage.
- **Rescan Loaded Modules:** Discover additional developer-link candidates in the running client.
- **Jump to Page:** Enter a page number, or use Previous Page / Next Page. Results are displayed 12 at a time.
- **Copy All Matching Links:** Copy every matching URL, not just the current page.
- Tap a result to view its available actions, copy it, save it, select it for the link tester or create a treatment link where applicable.

The catalog combines the public [experiment archive](https://gist.github.com/XYZenix/95de40ff80091c0ff7b0cfd610bd10d7), documented playground identifiers and locally discovered candidates. The documented playground identifiers are `mana`, `payments`, `virtual-currency`, `nitro`, `mfa`, `cms` and `void`.

Examples of URL formats:

```text
dev://experiment/EXPERIMENT_ID
dev://experiment/EXPERIMENT_ID/1
dev://playground/mana
```

> [!NOTE]
> A complete list of Discord's private developer links is not public. Archived experiments can be retired, unloaded or desktop-only. A recognized URL is not proof that the experiment exists, that the button works, or that the feature is supported on iOS. Treatment numbers are not automatically enumerated without configuration.

### Experiments and link utilities

| Tool | Purpose |
| --- | --- |
| Experiment Embed Override | Temporary client-side visibility override; resets when the app restarts. Does not grant staff permissions. |
| Check Embed Visibility | Check the current visibility function. |
| Current Link | Edit the selected developer URL. |
| Generate Experiment Link | Construct an experiment URL from an ID and optional treatment suffix. |
| Test Link | Check recognition of the experiment URL format, not experiment availability. |
| Copy Link | Copy the selected URL. |
| Copy Current Bundle URL | Copy the versioned bundle URL shown by the build. |

### Module Explorer

Search module paths, numeric IDs and available export names. Inspect an individual module by ID or browse developer-related modules. The explorer focuses on metadata and export names rather than export values, and does not intentionally load additional modules.

### Runtime diagnostics

| Utility | Purpose |
| --- | --- |
| Copy Runtime Report | Copy OS, display, theme and module-count information. |
| Display Metrics | View screen dimensions, pixel ratio and text scaling. |
| Decode Discord Snowflake | Convert a numeric Discord ID into its creation timestamp. |
| JavaScript Timing Test | Run a small local calculation; not a comprehensive benchmark. |
| Runtime Information | Check the platform and Hermes availability. |
| Memory Information | Read Hermes statistics when supported. |
| Version & Safety | View version and compatibility notes. |

## Building v3.0.0 from source (maintainers)

Regular users can skip this section. The build script uses your local compatible Kettu source checkout, not a previously published bundle.

Requirements: Python 3, Bun, a compatible Kettu checkout (default `~/Kettu`), and either internet access or a local experiment archive CSV.

Download [`build-devtools2-v3.py`](https://github.com/masonstudios/DevTools2/blob/main/build-devtools2-v3.py) from the repository. Save it in Downloads, then run:

```bash
python3 ~/Downloads/build-devtools2-v3.py
```

The script replaces the known older DevTools2 source, registers the native menu at startup, embeds the archive, builds Kettu, checks the output for expected feature markers and archive IDs, and creates:

```text
~/Downloads/kettu.js
~/Downloads/kettu-v3.0.0.js
```

It backs up affected source files and restores them if compilation fails. If the checkout layout differs, the script stops instead of blindly rewriting the source. For non-default paths or archive problems:

```bash
python3 ~/Downloads/build-devtools2-v3.py --source ~/Kettu --archive ~/Downloads/experiments.csv --output ~/Downloads/kettu.js
```

Use `--refresh-archive` to request a fresh archive instead of reusing an embedded copy. The local CSV option is available if network retrieval fails. The archive is public historical metadata, not a guarantee of working experiments.

### Publishing on GitHub Pages

1. Upload both generated JavaScript files to the publishing branch of `masonstudios/DevTools2`.
2. Keep `index.html`, `assets/`, `.nojekyll`, `README.md`, the build script and your existing `LICENSE` in the repository root. Do not delete the bundle files when replacing website assets.
3. In GitHub **Settings → Pages**, select **Deploy from a branch → main → / (root)** if using branch-based deployment. If your existing workflow deploys Pages, keep its configuration and ensure it includes these files.
4. Check the deployment status under **Actions** and open the exact site URL shown in Pages settings.
5. Open the versioned JavaScript URL directly. Verify the response is JavaScript, then use the site's Copy bundle URL button to configure Kettu.
6. Confirm the on-device version and catalog count after restarting. A new filename helps with caching but cannot fix incompatible native modules.

## Troubleshooting

| Problem | What to do |
| --- | --- |
| Old menu / missing catalog | Use the versioned URL, check its path and deployment, restart Kettu and verify the v3.0.0 release row. |
| HTTP 404 | Check both bundle files are in the publishing branch, Pages has deployed them and URL capitalization matches. |
| DevTools2 does not appear | Confirm custom loading and DevTools are enabled; reopen the native menu. The client must have a compatible screen registry. |
| Unknown Experiment / button does nothing | The feature may be unavailable, retired, not loaded or desktop-only. Format recognition does not establish support. |
| Saved links or visibility override disappear | These are session/temporary features. |
| App crashes or custom bundle is incompatible | Disable custom URL loading and restart. Use Kettu recovery options if necessary. |
| Build fails to retrieve archive | Use `--archive` with a local CSV from the public archive. |

When reporting a bug, include your Kettu version, Discord version, iOS version, the DevTools2 release shown in the menu, and a description or screenshot of the problem. Remove account details, tokens and private messages from logs and screenshots.

## Compatibility, credits and license

DevTools2 is unofficial and not affiliated with or endorsed by Discord or the upstream Kettu developers. Modified clients may violate Discord's Terms of Service. Internal modules and UI may change. The v3 builder checks bundle contents, but end-to-end compatibility on iOS is not guaranteed.

- [Kettu](https://github.com/C0C0B01/Kettu) — upstream project (GitHub mirror).
- [XYZenix](https://gist.github.com/XYZenix/95de40ff80091c0ff7b0cfd610bd10d7) — public experiment archive.
- [Vencord](https://github.com/Vendicated/Vencord) — public reference for developer link formats.
- masonstudios — DevTools2 modifications.

BSD 3-Clause. See the repository's [LICENSE](https://github.com/masonstudios/DevTools2/blob/main/LICENSE). Preserve upstream copyright notices and all applicable third-party license notices when redistributing.
