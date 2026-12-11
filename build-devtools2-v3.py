#!/usr/bin/env python3
"""Build a new Kettu bundle with DevTools2 from a local source checkout.
Does not read, download or require any previous kettu.js or GitHub repository.
"""
import argparse, csv, io, json, pathlib, re, shutil, subprocess, sys, tempfile, time, hashlib
import urllib.request, urllib.error
ARCHIVE_URL = "https://gist.githubusercontent.com/XYZenix/95de40ff80091c0ff7b0cfd610bd10d7/raw/experiments.csv"

def fetch(url, limit):
    print(f"Trying {url}", flush=True)
    req = urllib.request.Request(url, headers={"User-Agent":"DevTools2-builder/3.0.0", "Accept":"*/*"})
    try:
        with urllib.request.urlopen(req, timeout=30) as response:
            data = response.read(limit + 1)
    except (urllib.error.URLError, OSError) as exc:
        raise ValueError(f"{url}: {exc}") from exc
    if len(data) > limit:
        raise ValueError(f"Response too large: {url}")
    return data


def try_sources(label, sources, hint):
    errors = []
    for name, get in sources:
        try:
            data = get()
            print(f"{label}: loaded via {name}", flush=True)
            return data
        except Exception as exc:
            errors.append(f"{name}: {exc}")
            print(f"  Failed: {exc}", file=sys.stderr, flush=True)
    raise ValueError(f"Could not download {label}.\n" + "\n".join(errors) + "\n" + hint)


def read_archive(path=None):
    if path:
        return parse_archive(path.expanduser().read_text(encoding="utf-8-sig"))
    gist = "95de40ff80091c0ff7b0cfd610bd10d7"
    def gist_api():
        data = json.loads(fetch("https://api.github.com/gists/" + gist, 16_000_000))
        file = data["files"]["experiments.csv"]
        if file.get("truncated") or not file.get("content"):
            url = file["raw_url"]
            if not url.startswith("https://gist.githubusercontent.com/"):
                raise ValueError("Unexpected archive URL")
            return parse_archive(fetch(url, 8_000_000).decode("utf-8-sig"))
        return parse_archive(file["content"].lstrip("\ufeff"))
    urls = [
        "https://gist.githubusercontent.com/XYZenix/" + gist + "/raw",
        "https://gist.github.com/XYZenix/" + gist + "/raw/3274bd2b8cf8f17cb2d11b71707bc5d5f48cbe64/experiments.csv",
        ARCHIVE_URL,
    ]
    sources = [("GitHub Gist API", gist_api)]
    sources.extend((url, lambda url=url: parse_archive(fetch(url, 8_000_000).decode("utf-8-sig"))) for url in urls)
    return try_sources("experiment archive", sources, "Open https://gist.github.com/XYZenix/" + gist + " in your browser, save Raw as experiments.csv, then rerun with --archive ~/Downloads/experiments.csv")


def parse_archive(raw):
    if len(raw) > 8_000_000:
        raise ValueError("Archive unexpectedly large")
    reader = csv.DictReader(io.StringIO(raw))
    fields = {str(k).strip().lower(): k for k in reader.fieldnames or []}
    if "id" not in fields or "name" not in fields:
        raise ValueError("Unexpected archive format (expected id,name,hash,type CSV)")
    rows = {}
    for row in reader:
        eid = (row.get(fields["id"]) or "").strip()
        if not re.fullmatch(r"[A-Za-z0-9_.-]{1,200}", eid):
            continue
        name = (row.get(fields["name"]) or "").strip()[:250]
        typ = (row.get(fields.get("type", "")) or "").strip()[:50]
        rows[eid] = [eid, name, typ]
    if len(rows) < 100:
        raise ValueError("Archive is unexpectedly small; no output modified")
    return sorted(rows.values())


SOURCE = '// @ts-nocheck\n// DevTools2 modifications, masonstudios. BSD-3-Clause; see repository LICENSE.\n// Public experiment ID archive: XYZenix (gist 95de40ff80091c0ff7b0cfd610bd10d7).\nimport { useState, createElement, Fragment } from "react";\nimport * as RN from "react-native";\nimport { Alert, Platform, ScrollView, Appearance, processColor } from "react-native";\nimport { clipboard } from "@metro/common";\nimport { Stack, TableRow, TableRowGroup, TableSwitchRow } from "@metro/common/components";\nimport { findByProps } from "@metro/wrappers";\nimport { ErrorBoundary } from "@ui/components";\n\nconst registry = () => (globalThis as any).window?.modules ?? (globalThis as any).modules ?? {};\nlet restoreVisibility: (() => void) | undefined;\nconst show = (title: string, value: unknown) => Alert.alert(title, String(value));\nfunction visibilityModule(): any {\n    const m = findByProps("canSeeExperimentEmbeds");\n    if (typeof m?.canSeeExperimentEmbeds !== "function") throw new Error("Visibility module unavailable");\n    return m;\n}\nfunction setOverride(enabled: boolean) {\n    if (!enabled) { restoreVisibility?.(); restoreVisibility = undefined; return; }\n    if (restoreVisibility) return;\n    const m = visibilityModule();\n    const original = m.canSeeExperimentEmbeds;\n    const replacement = () => true;\n    if (!Reflect.set(m, "canSeeExperimentEmbeds", replacement) || m.canSeeExperimentEmbeds !== replacement) throw new Error("Export is not writable");\n    restoreVisibility = () => { if (m.canSeeExperimentEmbeds === replacement && !Reflect.set(m, "canSeeExperimentEmbeds", original)) throw new Error("Restart Discord to reset the override"); };\n}\nfunction safely(fn: () => void) { try { fn(); } catch (e) { show("DevTools2", e); } }\n\nconst jsx = (type, props, key?) => createElement(type, key == null ? props : {...props, key});\nconst jsxs = jsx;\nconst DT2_ARCHIVE = ARCHIVE_PLACEHOLDER;\nfunction dt2Archive() { return DT2_ARCHIVE; }\nfunction getScreenBackground() {\n    let theme = Appearance.getColorScheme() ?? "dark";\n    try {\n        for (const m of Object.values(registry()) as any[]) {\n            if (!String(m?.__filePath ?? "").endsWith("/ThemeStore.tsx")) continue;\n            const store = (m.publicModule?.exports ?? m.exports)?.default;\n            theme = store?.theme ?? theme;\n            break;\n        }\n        const mod: any = findByProps("SemanticColor");\n        const colors = mod?.default ?? mod;\n        const tokens = colors?.colors ?? mod?.SemanticColor;\n        const resolver = colors?.meta ?? colors?.internal;\n        const token = tokens?.BACKGROUND_MOBILE_PRIMARY ?? tokens?.BG_BASE_PRIMARY ?? tokens?.BACKGROUND_PRIMARY;\n        if (token != null && resolver?.resolveSemanticColor) {\n            const value = processColor(resolver.resolveSemanticColor(theme, token));\n            if (typeof value === "number") return "#" + (value & 0xffffff).toString(16).padStart(6, "0");\n        }\n    } catch {}\n    return theme === "light" ? "#ffffff" : theme === "amoled" || theme === "midnight" ? "#000000" : "#1c1d21";\n}\n\n  function dt2ExtraGroups() {\n    const row = (label, subLabel, action) => jsx(TableRow, {\n      label, subLabel, onPress: () => safely(action)\n    });\n    const group = (title, children) => jsxs(TableRowGroup, { title, children });\n    const alertReport = (title, report) => {\n      const text = String(report);\n      RN.Alert.alert(title, text.length > 1500 ? text.slice(0, 1500) + "\\n… Copy full report for more." : text, [\n        { text: "Close", style: "cancel" },\n        { text: "Copy", onPress: () => safely(() => clipboard.setString(text)) }\n      ]);\n    };\n    const entries = () => Object.entries(registry());\n    const exportsOf = m => {\n      // Inspect only already available exports; never load a module or call getters.\n      try {\n        const own = (o, k) => o && Object.getOwnPropertyDescriptor(o, k)?.value;\n        return own(own(m, "publicModule"), "exports") ?? own(m, "exports");\n      } catch (_) { return undefined; }\n    };\n    const pathOf = m => String(m?.__filePath ?? "");\n    const namesOf = m => {\n      try { const ex = exportsOf(m); return ex == null ? [] : Object.getOwnPropertyNames(ex); }\n      catch (_) { return []; }\n    };\n    const prompt = (title, message, cb) => RN.Alert.prompt(title, message,\n      value => { if (typeof value === "string" && value.trim()) safely(() => cb(value.trim())); }, "plain-text");\n    const reportModules = (query, byExport) => {\n      const q = query.toLowerCase();\n      const hits = entries().filter(([id, m]) => byExport\n        ? namesOf(m).some(name => name.toLowerCase().includes(q))\n        : id === q || pathOf(m).toLowerCase().includes(q));\n      const lines = hits.slice(0, 150).map(([id, m]) => {\n        const names = namesOf(m).filter(name => !byExport || name.toLowerCase().includes(q));\n        return `${id} | ${pathOf(m) || "(no path)"}${byExport ? " | " + names.slice(0, 12).join(", ") : ""}`;\n      });\n      alertReport(`${hits.length} matching modules`, lines.length ? lines.join("\\n") + (hits.length > 150 ? "\\n(First 150 matches)" : "") : "No matches.");\n    };\n    const runtimeReport = () => {\n      const all = entries();\n      const screen = RN.Dimensions.get("screen");\n      const windowSize = RN.Dimensions.get("window");\n      const named = all.filter(([, m]) => pathOf(m)).length;\n      return [\n        "DevTools2 v3.0.0",\n        `Platform: ${RN.Platform.OS} ${RN.Platform.Version}`,\n        `Theme: ${RN.Appearance?.getColorScheme?.() ?? "unknown"}`,\n        `Screen: ${screen.width} × ${screen.height} logical px`,\n        `Window: ${windowSize.width} × ${windowSize.height} logical px`,\n        `Scale: ${screen.scale}; font scale: ${screen.fontScale}`,\n        `Metro registry: ${all.length} entries`,\n        `Named module paths: ${named}`,\n        `Hermes: ${Boolean(globalThis.HermesInternal)}`,\n        `Generated: ${new Date().toISOString()}`\n      ].join("\\n");\n    };\n    return [\n      group("Module Explorer", [\n        row("Search Module Paths", "Search by name, path or exact numeric ID", () => prompt("Search module paths", "Enter a path fragment or module ID", q => reportModules(q, false))),\n        row("Search Export Names", "Already available exports only; no values", () => prompt("Search exports", "Enter an export name or fragment", q => reportModules(q, true))),\n        row("Inspect Module by ID", "View path and export names, not values", () => prompt("Module ID", "Enter a numeric Metro module ID", id => {\n          if (!/^\\d+$/.test(id)) return show("Module ID", "Enter digits only.");\n          const m = registry()[id];\n          if (!m) return show("Module ID", "Module not found.");\n          alertReport(`Module ${id}`, `${pathOf(m) || "(no path)"}\\n\\nExport names:\\n${namesOf(m).join("\\n") || "No available export names."}`);\n        })),\n        row("Browse Developer Modules", "List local DevTools and experiment module paths", () => {\n          const hits = entries().filter(([, m]) => /(?:^|\\/)(?:devtools|experiments)\\//i.test(pathOf(m)));\n          alertReport(`${hits.length} developer modules`, hits.slice(0, 150).map(([id, m]) => `${id} | ${pathOf(m)}`).join("\\n") || "No matching paths.");\n        })\n      ]),\n      group("Utilities & Diagnostics", [\n        row("Copy Runtime Report", "OS, screen, theme and module counts; no account data", () => alertReport("Runtime Report", runtimeReport())),\n        row("Display Metrics", "Screen size, pixel ratio and text scaling", () => {\n          const s = RN.Dimensions.get("screen"), w = RN.Dimensions.get("window");\n          alertReport("Display Metrics", `Screen: ${s.width} × ${s.height}\\nWindow: ${w.width} × ${w.height}\\nPixel ratio: ${s.scale}\\nFont scale: ${s.fontScale}`);\n        }),\n        row("Decode Discord Snowflake", "Convert a copied Discord ID into its creation timestamp", () => prompt("Snowflake", "Paste a numeric Discord ID", id => {\n          if (!/^\\d{1,20}$/.test(id) || typeof BigInt !== "function") return show("Snowflake", "Enter a valid numeric ID. BigInt support is required.");\n          const n = BigInt(id);\n          if (n > BigInt("18446744073709551615")) return show("Snowflake", "ID exceeds 64 bits.");\n          const time = Number(n >> BigInt(22)) + 1420070400000;\n          const date = new Date(time);\n          alertReport("Snowflake Timestamp", `ID: ${id}\\nUTC: ${date.toISOString()}\\nLocal: ${date.toLocaleString()}\\nUnix milliseconds: ${time}`);\n        })),\n        row("JavaScript Timing Test", "Small local calculation; approximate runtime speed", () => {\n          const now = () => globalThis.performance?.now?.() ?? Date.now();\n          let sum = 0; const start = now();\n          for (let i = 0; i < 100000; i++) sum = (sum + i) % 1000003;\n          const elapsed = now() - start;\n          alertReport("Timing Test", `100,000 iterations: ${elapsed.toFixed(2)} ms\\nChecksum: ${sum}\\nA rough local measurement, not an FPS or device benchmark.`);\n        })\n      ]),\n      group("About DevTools2", [\n        row("Version & Safety", "v3.0.0 · local tools and link catalog", () => show("DevTools2 v3.0.0", "This build includes a visible catalog and local diagnostics. It does not grant staff permissions, download private builds, or restore removed experiments."))\n      ])\n    ];\n  }\n\n  function dt2DiscoverDevLinks() {\n    const result = new Map(), visited = new WeakSet();\n    const archivedIds = new Set(dt2Archive().map(e => e[0]));\n    const own = (o, k) => o && Object.getOwnPropertyDescriptor(o, k)?.value;\n    const add = (url, path) => {\n      if (/^dev:\\/\\/[A-Za-z][A-Za-z0-9_-]*(?:\\/[A-Za-z0-9_.-]+)+$/.test(url)) result.set(url, path);\n    };\n    let budget = 100000;\n    function walk(value, depth, path, key) {\n      if (budget-- <= 0 || depth > 5) return;\n      if (typeof value === "string") {\n        if (value.length > 2048) return;\n        for (const match of value.match(/dev:\\/\\/[A-Za-z][A-Za-z0-9_-]*(?:\\/[A-Za-z0-9_.-]+)+/g) || []) add(match, path);\n        if (/^(?:id|name|experimentId|experimentName|key)$/i.test(key) && (archivedIds.has(value) || /^20\\d{2}-\\d{2}[-_][A-Za-z0-9_.-]+$/.test(value))) add("dev://experiment/" + value, path);\n        return;\n      }\n      if (!value || typeof value !== "object" || visited.has(value)) return;\n      visited.add(value);\n      // Only inspect own data properties of already loaded experiment definitions.\n      // Do not read stores, account data, getters, functions or lazy modules.\n      try {\n        const proto = Object.getPrototypeOf(value);\n        if (proto !== Object.prototype && proto !== null && !Array.isArray(value)) return;\n        for (const k of Object.getOwnPropertyNames(value)) {\n          if (budget <= 0) break;\n          if (/token|secret|password|session|account|userData/i.test(k)) continue;\n          walk(own(value,k), depth+1, path, k);\n        }\n      } catch (_) {}\n    }\n    for (const m of Object.values(registry())) {\n      if (budget <= 0) break;\n      try {\n        const path = String(m?.__filePath ?? "");\n        if (!/experiment|playground|devtools|codedlinks/i.test(path) || /Store|Manager|ActionCreator|account|auth|age_gate|nsfw/i.test(path)) continue;\n        const ex = own(own(m,"publicModule"),"exports") ?? own(m,"exports");\n        walk(ex,0,path,"");\n      } catch (_) {}\n    }\n    return Array.from(result, ([url,path]) => ({url,path}));\n  }\n  function Dt2DevLinkCatalog({selectLink}) {\n    const [local,setLocal] = useState([]);\n    const [filter,setFilter] = useState("");\n    const [scope,setScope] = useState("All");\n    const [page,setPage] = useState(0);\n    const [scanned,setScanned] = useState(false);\n    const [saved,setSaved] = useState([]);\n    const row = (label,subLabel,onPress,key) => jsx(TableRow,{label,subLabel,onPress:()=>safely(onPress)},key ?? label);\n    const group = (children) => jsxs(TableRowGroup,{title:"Dev Links Catalog",children});\n    const refresh = () => { setLocal(dt2DiscoverDevLinks()); setScanned(true); setPage(0); };\n    const byUrl = new Map();\n    for (const [id,name,type] of dt2Archive()) {\n      const url = "dev://experiment/"+id;\n      byUrl.set(url,{url,name:name || id,type,source:"Archive"});\n    }\n    for (const id of ["mana","payments","virtual-currency","nitro","mfa","cms","void"]) {\n      const url = "dev://playground/"+id;\n      byUrl.set(url,{url,name:id,type:"Playground",source:"Documented"});\n    }\n    for (const {url,path} of local) {\n      const old = byUrl.get(url);\n      byUrl.set(url,{url,name:old?.name || url.split("/").slice(3).join("/"),type:old?.type || "Local candidate",source:"Found locally",path});\n    }\n    const q=filter.toLowerCase();\n    const all=Array.from(byUrl.values()).sort((a,b)=>Number(b.type==="Playground")-Number(a.type==="Playground") || b.url.localeCompare(a.url));\n    const hits=all.filter(e=>(scope==="All" || (scope==="Saved" && saved.includes(e.url)) || (scope==="Local" && e.source==="Found locally") || (scope==="Playgrounds" && e.url.startsWith("dev://playground/")) || (scope==="Experiments" && e.url.startsWith("dev://experiment/"))) && `${e.url} ${e.name} ${e.type}`.toLowerCase().includes(q));\n    const last=Math.max(0,Math.ceil(hits.length/12)-1), current=Math.min(page,last);\n    const copy = text => {clipboard.setString(text);show("Dev Links","Copied to clipboard.");};\n    const detail = e => RN.Alert.alert(e.name,`${e.url}\\n\\n${e.source}${e.path ? "\\n"+e.path : ""}\\nAvailability not verified.`,[\n      {text:"Close",style:"cancel"},\n      {text:"Copy link",onPress:()=>safely(()=>copy(e.url))},\n      {text:"More actions",onPress:()=>RN.Alert.alert("Link actions", e.url,[\n        {text:saved.includes(e.url)?"Remove from saved":"Save for this session",onPress:()=>setSaved(old=>old.includes(e.url)?old.filter(x=>x!==e.url):[...old,e.url])},\n        {text:"Use in link tester",onPress:()=>{selectLink(e.url);show("Link tester","Selected. Scroll to Developer Links below the catalog.");}},\n        ...(e.url.startsWith("dev://experiment/") && !/\\/-?\\d+$/.test(e.url) ? [{text:"Copy with treatment…",onPress:()=>RN.Alert.prompt("Treatment","Enter an actual treatment number from Experiment Overrides.",v=>safely(()=>{if (/^-?\\d+$/.test(v?.trim() || "")) copy(e.url+"/"+v.trim()); else show("Treatment","Enter a whole number.");}),"plain-text")}] : []),\n        {text:"Cancel",style:"cancel"}\n      ])}\n    ]);\n    const rows=[\n      jsx(TableRow,{label:"Dev Links — Browse All",subLabel:`${all.length.toLocaleString()} distinct links · ${local.length} local candidates`},"catalog-count"),\n      row("Search Dev Links",filter || "Search names, IDs and URLs",()=>RN.Alert.prompt("Search Dev Links","Leave blank to show all",v=>{setFilter(String(v ?? "").trim());setPage(0);},"plain-text",filter)),\n      row("Filter",scope,()=>RN.Alert.alert("Filter links","Choose a category",["All","Experiments","Playgrounds","Local","Saved"].map(s=>({text:s,onPress:()=>{setScope(s);setPage(0);}})).concat([{text:"Cancel",style:"cancel"}]))),\n      row("Saved Links",`${saved.length} saved this session`,()=>{setScope("Saved");setPage(0);}),\n      row("Rescan Loaded Modules",scanned?`${local.length} local candidates found` : "Read-only scan",refresh),\n      row("Jump to Page",`Page ${current+1} / ${last+1}`,()=>RN.Alert.prompt("Jump to Page",`Enter 1 to ${last+1}`,v=>{const n=Number(v);if(Number.isInteger(n)&&n>=1&&n<=last+1)setPage(n-1);else show("Page","Enter a valid page number.");},"plain-text",String(current+1))),\n      row("Copy All Matching Links",`${hits.length.toLocaleString()} links · not just this page`,()=>copy(hits.map(e=>e.url).join("\\n"))),\n      row("About This Catalog","Archive + documented playgrounds + local candidates",()=>show("Catalog coverage","The archive includes retired and desktop-only experiments. Local candidates are strings or IDs found in loaded module exports, not proof of registration. No exhaustive private Discord catalog is available. Treatment numbers are not enumerated without configuration.")),\n      jsx(TableRow,{label:"Results",subLabel:`${hits.length.toLocaleString()} matches · Page ${current+1} of ${last+1}`},"results")\n    ];\n    if(current>0) rows.push(row("Previous Page",`${current} of ${last+1}`,()=>setPage(current-1)));\n    for(const e of hits.slice(current*12,current*12+12)) rows.push(row(e.name,`${e.url}\\n${e.source}`,()=>detail(e),e.url));\n    if(current<last) rows.push(row("Next Page",`${current+2} of ${last+1}`,()=>setPage(current+1)));\n    if(!hits.length) rows.push(row("No matching links","Change search or filter",()=>{setFilter("");setScope("All");setPage(0);}));\n    return group(rows);\n  }\n\nfunction DevTools2() {\n    const [enabled, setEnabled] = useState(Boolean(restoreVisibility));\n    const [link, setLink] = useState("dev://experiment/2025-10-clicker-game/1");\n    const [result, setResult] = useState("Not tested");\n    return <ErrorBoundary>\n        <ScrollView style={{ flex: 1, backgroundColor: getScreenBackground() }} contentContainerStyle={{ flexGrow: 1, paddingBottom: 40 }} showsVerticalScrollIndicator={false}>\n            <Stack style={{ paddingHorizontal: 16, paddingVertical: 20 }} spacing={16}>\n                <TableRowGroup title="DevTools2 · Release">\n                    <TableRow label="DevTools2 v3.0.0" subLabel={`${dt2Archive().length.toLocaleString()} archived experiments · Catalog loaded`} onPress={()=>show("DevTools2 v3.0.0", "Fresh build. Catalog is embedded and always visible. Website: https://masonstudios.github.io/DevTools2/")} />\n                    <TableRow label="Copy Current Bundle URL" subLabel="Versioned URL · avoids stale caches" onPress={()=>safely(()=>{clipboard.setString("https://masonstudios.github.io/DevTools2/kettu-v3.0.0.js");show("DevTools2","Copied versioned URL.");})} />\n                </TableRowGroup>\n                <Dt2DevLinkCatalog selectLink={(value) => { setLink(value); setResult("Not tested"); }} />\n                <TableRowGroup title="Experiments">\n                    <TableSwitchRow label="Experiment Embed Override" subLabel="Temporary · resets on restart" value={enabled} onValueChange={(v: boolean) => { safely(() => setOverride(v)); setEnabled(Boolean(restoreVisibility)); }} />\n                    <TableRow label="Check Embed Visibility" onPress={() => safely(() => show("Embed Visibility", visibilityModule().canSeeExperimentEmbeds()))} />\n                </TableRowGroup>\n                <TableRowGroup title="Developer Links">\n                    <TableRow label="Current Link" subLabel={link} onPress={() => Alert.prompt("Developer Link", "Enter a developer URL", (v: string) => { if (v?.trim()) { setLink(v.trim()); setResult("Not tested"); } }, "plain-text", link)} />\n                    <TableRow label="Generate Experiment Link" onPress={() => Alert.prompt("Experiment ID", "Enter an ID, optionally followed by /1", (v: string) => { if (v?.trim()) { setLink("dev://experiment/" + v.trim()); setResult("Not tested"); } })} />\n                    <TableRow label="Test Link" subLabel={result} onPress={() => safely(() => { const m = findByProps("isExperimentEmbedURL"); if (typeof m?.isExperimentEmbedURL !== "function") throw new Error("Link checker unavailable"); const valid = m.isExperimentEmbedURL(link); setResult(valid ? "Recognized format" : "Not recognized"); show("Link Test", valid ? "Recognized URL format; experiment availability is not checked." : "Not recognized"); })} />\n                    <TableRow label="Copy Link" onPress={() => safely(() => { clipboard.setString(link); show("DevTools2", "Link copied"); })} />\n                </TableRowGroup>\n                {dt2ExtraGroups().map((element, i) => createElement(Fragment, {key:i}, element))}\n                <TableRowGroup title="Developer Utilities">\n                    <TableRow label="Module Inspector" subLabel="Search Metro module paths" onPress={() => Alert.prompt("Module Inspector", "Enter a module path or name", (q: string) => { if (!q?.trim()) return; const matches = Object.entries(registry()).filter(([, m]: [string, any]) => String(m?.__filePath ?? "").toLowerCase().includes(q.toLowerCase())); show(`${matches.length} matches`, matches.slice(0, 20).map(([id, m]: [string, any]) => `${id}: ${m.__filePath}`).join("\\n") || "No matches"); })} />\n                    <TableRow label="Runtime Information" onPress={() => show("Runtime Information", `Platform: ${Platform.OS} ${Platform.Version}\\nMetro modules: ${Object.keys(registry()).length}\\nHermes: ${Boolean((globalThis as any).HermesInternal)}`)} />\n                    <TableRow label="Memory Information" onPress={() => safely(() => { const stats = (globalThis as any).HermesInternal?.getInstrumentedStats?.(); show("Memory Information", stats ? JSON.stringify(stats, null, 2) : "Unavailable"); })} />\n                </TableRowGroup>\n            </Stack>\n        </ScrollView>\n    </ErrorBoundary>;\n}\n\n// Discord lazily loads this registry; locate by export/path rather than a build-specific ID.\nexport default function installNativeDevTools2() {\n    let warned = false;\n    let installed: any;\n    let previous: any;\n    let ours: any;\n    const attempt = () => {\n        try {\n            let screens: any;\n            for (const m of Object.values(registry()) as any[]) {\n                if (!String(m?.__filePath ?? "").endsWith("/DevToolsScreens.tsx")) continue;\n                screens = (m.publicModule?.exports ?? m.exports)?.DevToolsScreens;\n                if (screens) break;\n            }\n            if (!screens || typeof screens !== "object") return;\n            if (ours && screens.devTools2 === ours) { clearInterval(timer); return; }\n            const templates = Object.values(screens).filter((v: any) => v && typeof v === "object" && "headerTitle" in v && "render" in v && "Icon" in v) as any[];\n            const template = [screens.quickActions, screens.experiments, ...templates].find(v => v && "headerTitle" in v && "render" in v && "Icon" in v);\n            if (!template || (!Object.isExtensible(screens) && !Object.prototype.hasOwnProperty.call(screens,"devTools2"))) {\n                if (!warned) { console.warn("[DevTools2] Native screen registry is incompatible; no screen injected."); warned = true; }\n                return;\n            }\n            // Only use the verified descriptor shape; do not alter existing screens.\n            previous = Object.getOwnPropertyDescriptor(screens,"devTools2");\n            ours = { headerTitle: "DevTools2", Icon: template.Icon, render: () => <DevTools2 /> };\n            if (!Reflect.set(screens,"devTools2",ours) || screens.devTools2 !== ours) throw new Error("Native DevTools2 screen is not writable");\n            installed = screens;\n            clearInterval(timer);\n            console.log("[DevTools2 v3.0.0] Native screen registered");\n        } catch (e) { if (!warned) { console.warn("[DevTools2] Registration failed", e); warned = true; } }\n    };\n    const timer = setInterval(attempt, 750);\n    attempt();\n    return () => { clearInterval(timer); restoreVisibility?.(); restoreVisibility = undefined; if (installed?.devTools2 === ours && ours) { if (previous) Object.defineProperty(installed,"devTools2",previous); else delete installed.devTools2; } };\n}'

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source', type=pathlib.Path, default=pathlib.Path.home()/'Kettu')
    parser.add_argument('--refresh-archive', action='store_true', help='Download fresh public archive rather than reuse a validated embedded copy')
    parser.add_argument('--archive', type=pathlib.Path, help='Local experiments.csv (optional if network works)')
    parser.add_argument('--output', type=pathlib.Path, default=pathlib.Path.home()/'Downloads'/'kettu.js')
    args = parser.parse_args()
    root = args.source.expanduser().resolve()
    out = args.output.expanduser().resolve()
    reg = root/'src/core/ui/settings/index.ts'
    entry = root/'src/index.ts'
    old = root/'src/core/ui/settings/pages/DevTools2/index.tsx'
    new = root/'src/core/ui/devtools2.tsx'
    bun = shutil.which('bun') or str(pathlib.Path.home()/'.bun/bin/bun')
    if not pathlib.Path(bun).is_file(): raise ValueError('Bun not found; install Bun first.')
    if not all(p.is_file() for p in (reg, entry, root/'package.json')):
        raise ValueError(f'Kettu source not found at {root}. Pass --source /path/to/Kettu.')
    s,t = reg.read_text(),entry.read_text()
    pat=r'\n[ \t]*\{\s*key:\s*["\']KETTU_DEVTOOLS2["\'],\s*title:\s*\(\)\s*=>\s*["\']DevTools2["\'],\s*icon:\s*findAssetId\(["\']WrenchIcon["\']\),\s*render:\s*\(\)\s*=>\s*import\(["\']@core/ui/settings/pages/DevTools2["\']\)\s*\},'
    clean = re.sub(pat,'',s)
    if 'KETTU_DEVTOOLS2' in clean:
        raise ValueError('Old settings entry differs from installer; no changes made.')
    if 'installNativeDevTools2' not in t:
        t='import installNativeDevTools2 from "@core/ui/devtools2";\n'+t
        t,n=re.subn(r'(?m)^([ \t]*)(logger\.log\(["\']Kettu is ready!["\']\);)',r'\1lib.unload.push(installNativeDevTools2());\n\1\2',t,count=1)
        if n!=1: raise ValueError('Startup hook differs from known Kettu source; no changes made.')
    elif '@core/ui/devtools2' not in t or 'installNativeDevTools2()' not in t:
        raise ValueError('Existing startup integration differs; no changes made.')
    if len(re.findall(r'installNativeDevTools2\s*\(\s*\)', t)) != 1:
        raise ValueError('Expected exactly one native DevTools2 startup hook. No files changed.')
    # Reuse a validated archive already embedded in local source when available.
    # Never require a previous GitHub bundle.
    archive = None
    if not args.archive and not args.refresh_archive and new.is_file():
        prior = new.read_text(encoding='utf-8')
        match = re.search(r'(?:function dt2Archive\(\) \{ return |const DT2_ARCHIVE = )(?=\[)', prior)
        if match:
            try:
                rows, _ = json.JSONDecoder().raw_decode(prior[match.end():])
                if isinstance(rows,list) and len(rows)>=100 and all(isinstance(r,list) and len(r)==3 and all(isinstance(x,str) for x in r) and re.fullmatch(r'[A-Za-z0-9_.-]{1,200}',r[0]) for r in rows):
                    archive = sorted({r[0]:r for r in rows}.values())
                    print('Reusing validated public experiment archive from local source.',flush=True)
            except (ValueError, TypeError): pass
    if archive is None:
        print('Loading public experiment archive...',flush=True)
        archive=read_archive(args.archive)
    print(f'Loaded {len(archive):,} unique experiment IDs.',flush=True)
    source=SOURCE.replace('ARCHIVE_PLACEHOLDER',json.dumps(archive,ensure_ascii=True,separators=(',',':')),1)
    files=[reg,entry,old,new]
    backup=root/('.devtools2-backup-'+str(time.time_ns()))
    backup.mkdir()
    for f in files:
        if f.exists():
            dest=backup/f.relative_to(root);dest.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(f,dest)
    try:
        new.parent.mkdir(parents=True,exist_ok=True)
        new.write_text(source,encoding='utf-8')
        reg.write_text(clean,encoding='utf-8');entry.write_text(t,encoding='utf-8')
        if old.exists(): old.unlink()
        if not (root/'node_modules').exists(): subprocess.run([bun,'install'],cwd=root,check=True)
        print('Building a fresh Kettu bundle...',flush=True)
        before={p:p.stat().st_mtime_ns for p in (root/'dist/kettu.js',root/'dist/bundle.js') if p.is_file()}
        subprocess.run([bun,'run','build'],cwd=root,check=True)
        candidates=[p for p in (root/'dist/kettu.js',root/'dist/bundle.js') if p.is_file() and p.stat().st_mtime_ns!=before.get(p)]
        required = ('DevTools2 v3.0.0','Dev Links — Browse All','Dev Links Catalog','Search Module Paths','Jump to Page','Saved Links','dev://playground/','Native screen registered')
        built = None
        for candidate in candidates:
            content = candidate.read_text(encoding='utf-8')
            # esbuild may encode non-ASCII characters as JS escapes.
            normalized = re.sub(r'\\u([0-9A-Fa-f]{4})',lambda m:chr(int(m.group(1),16)),content)
            if all(marker in normalized for marker in required) and all(json.dumps(row[0]) in content for row in archive):
                built = candidate
                break
        if built is None: raise ValueError('Build completed but no fresh DevTools2 bundle found in dist/.')
        node=shutil.which('node')
        if node: subprocess.run([node,'--check',str(built)],check=True)
        out.parent.mkdir(parents=True,exist_ok=True)
        if out.exists(): shutil.copy2(out,out.with_name(out.name+'.previous-'+str(time.time_ns())))
        if out!=built:
            with tempfile.TemporaryDirectory(dir=out.parent) as td:
                tmp=pathlib.Path(td)/'kettu.js';shutil.copy2(built,tmp);tmp.replace(out)
    except BaseException:
        for f in files:
            saved=backup/f.relative_to(root)
            if saved.exists(): f.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(saved,f)
            elif f.exists(): f.unlink()
        print(f'Source restored. Backup: {backup}',file=sys.stderr)
        raise
    versioned = out.with_name('kettu-v3.0.0.js')
    if out != versioned:
        if versioned.exists(): shutil.copy2(versioned,versioned.with_name(versioned.name+'.previous-'+str(time.time_ns())))
        shutil.copy2(out, versioned)
    print(f'Created fresh DevTools2 v3.0.0: {out}')
    print(f'Versioned copy: {versioned}')
    print(f'SHA-256: {hashlib.sha256(out.read_bytes()).hexdigest()}')
    print(f'Embedded archive: {len(archive):,} experiment IDs. Verified in compiled output.')
    print(f'Source backup: {backup}')
    print('Upload both kettu.js and kettu-v3.0.0.js to the root of masonstudios/DevTools2.')
    print('Use https://masonstudios.github.io/DevTools2/kettu-v3.0.0.js in Kettu.')

if __name__=='__main__':
    try: main()
    except Exception as e:
        print(f'Build stopped: {e}',file=sys.stderr)
        sys.exit(1)
