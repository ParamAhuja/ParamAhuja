import datetime
import html
import json
import os
import urllib.request
from pathlib import Path

GITHUB_USER = "ParamAhuja"
HF_USER = "ParamDev"
OUTPUT_PATH = Path("assets/neural-hud.svg")

TAGLINES = [
    "Training leaner LLMs with PEFT & QLoRA",
    "Building multi-agent systems & streaming APIs",
    "Shipping local-first software",
    "Turning ML research into production systems",
]


def fetch_json(url: str, headers: dict | None = None):
    req = urllib.request.Request(url, headers=headers or {"User-Agent": "ParamAhuja-HUD"})
    with urllib.request.urlopen(req, timeout=15) as resp:
        return json.loads(resp.read().decode("utf-8"))


def get_telemetry() -> dict:
    gh_headers = {
        "User-Agent": "ParamAhuja-HUD",
        "Accept": "application/vnd.github+json",
    }
    token = os.environ.get("GITHUB_TOKEN")
    if token:
        gh_headers["Authorization"] = f"Bearer {token}"

    # 1. Public repos count
    repos_str = "20+"
    try:
        user_data = fetch_json(f"https://api.github.com/users/{GITHUB_USER}", gh_headers)
        repos_str = str(user_data.get("public_repos", "20+"))
    except Exception:
        pass

    # 2. Latest commit SHA (checks public events, falls back to most recently pushed repo)
    latest_sha = "ACTIVE"
    try:
        events = fetch_json(
            f"https://api.github.com/users/{GITHUB_USER}/events/public?per_page=15",
            gh_headers,
        )
        for ev in events:
            if ev.get("type") == "PushEvent":
                payload = ev.get("payload", {})
                head = payload.get("head")
                if head:
                    latest_sha = head[:7]
                    break
                commits = payload.get("commits", [])
                if commits:
                    latest_sha = commits[-1]["sha"][:7]
                    break
        if latest_sha == "ACTIVE":
            repos = fetch_json(
                f"https://api.github.com/users/{GITHUB_USER}/repos?sort=pushed&per_page=1",
                gh_headers,
            )
            if repos:
                repo_name = repos[0]["full_name"]
                commits = fetch_json(
                    f"https://api.github.com/repos/{repo_name}/commits?per_page=1",
                    gh_headers,
                )
                if commits:
                    latest_sha = commits[0]["sha"][:7]
    except Exception:
        pass

    # 3. Hugging Face public models + datasets count
    hf_str = "LIVE"
    try:
        models = fetch_json(f"https://huggingface.co/api/models?author={HF_USER}")
        datasets = fetch_json(f"https://huggingface.co/api/datasets?author={HF_USER}")
        total_hf = len(models) + len(datasets)
        if total_hf > 0:
            hf_str = str(total_hf)
    except Exception:
        pass

    # 4. Sync date in IST (UTC+05:30)
    ist = datetime.timezone(datetime.timedelta(hours=5, minutes=30))
    now_ist = datetime.datetime.now(ist)
    sync_str = now_ist.strftime("%d %b IST").upper()

    return {
        "repos": html.escape(repos_str),
        "hf_count": html.escape(hf_str),
        "latest_sha": html.escape(latest_sha),
        "sync_time": html.escape(sync_str),
    }


def build_neural_graph() -> str:
    layers = [
        [(615, 68), (615, 112), (615, 156), (615, 200)],
        [(715, 50), (715, 92), (715, 134), (715, 176), (715, 218)],
        [(815, 50), (815, 92), (815, 134), (815, 176), (815, 218)],
        [(915, 86), (915, 134), (915, 182)],
    ]

    base_edges = []
    pulse_edges = []

    # Active pathways to animate with glowing packets
    active_links = {
        (0, 0, 1): ("#00dfd8", 0.0, 2.4),
        (0, 1, 2): ("#ff007f", 0.6, 2.2),
        (0, 2, 1): ("#00dfd8", 1.2, 2.6),
        (0, 2, 3): ("#ff007f", 0.3, 2.5),
        (0, 3, 4): ("#00dfd8", 1.5, 2.3),
        (1, 0, 1): ("#ff007f", 0.9, 2.4),
        (1, 1, 0): ("#00dfd8", 0.4, 2.2),
        (1, 1, 2): ("#00dfd8", 1.1, 2.1),
        (1, 2, 3): ("#ff007f", 0.2, 2.5),
        (1, 3, 2): ("#00dfd8", 1.4, 2.3),
        (1, 4, 3): ("#ff007f", 0.8, 2.6),
        (2, 0, 0): ("#00dfd8", 0.5, 2.0),
        (2, 1, 0): ("#ff007f", 1.3, 2.4),
        (2, 2, 1): ("#00dfd8", 0.2, 2.1),
        (2, 3, 1): ("#ff007f", 1.0, 2.3),
        (2, 3, 2): ("#00dfd8", 0.7, 2.5),
        (2, 4, 2): ("#ff007f", 1.6, 2.2),
    }

    for l_idx in range(len(layers) - 1):
        src_layer = layers[l_idx]
        dst_layer = layers[l_idx + 1]
        for i, (x1, y1) in enumerate(src_layer):
            for j, (x2, y2) in enumerate(dst_layer):
                base_edges.append(
                    f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" '
                    f'stroke="#7928ca" stroke-width="0.9" opacity="0.22" />'
                )
                key = (l_idx, i, j)
                if key in active_links:
                    color, delay, dur = active_links[key]
                    pulse_edges.append(
                        f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" '
                        f'stroke="{color}" stroke-width="1.8" stroke-linecap="round" '
                        f'class="signal-edge" filter="url(#neonGlow)" '
                        f'style="animation-duration:{dur}s;animation-delay:{delay}s;" />'
                    )

    nodes = []
    layer_colors = ["#00dfd8", "#7928ca", "#ff007f", "#00dfd8"]
    for l_idx, layer in enumerate(layers):
        color = layer_colors[l_idx]
        for n_idx, (cx, cy) in enumerate(layer):
            delay = round((l_idx * 0.45) + (n_idx * 0.2), 2)
            nodes.append(
                f'<circle cx="{cx}" cy="{cy}" r="8.5" fill="none" stroke="{color}" '
                f'stroke-width="1" class="node-halo" style="animation-delay:{delay}s;" />'
                f'<circle cx="{cx}" cy="{cy}" r="4" fill="#0d1117" stroke="{color}" '
                f'stroke-width="1.8" filter="url(#neonGlow)" />'
                f'<circle cx="{cx}" cy="{cy}" r="1.5" fill="#ffffff" />'
            )

    return "\n    ".join(base_edges + pulse_edges + nodes)


def render_svg(stats: dict) -> str:
    neural_svg = build_neural_graph()

    tagline_nodes = []
    for idx, line in enumerate(TAGLINES):
        delay = idx * 4
        tagline_nodes.append(
            f'<text x="58" y="170" class="mono tagline-item" '
            f'style="animation-delay:{delay}s;">'
            f'<tspan fill="#ff007f">&gt;</tspan> {html.escape(line)}</text>'
        )
    taglines_svg = "\n  ".join(tagline_nodes)

    return f'''<svg width="1000" height="280" viewBox="0 0 1000 280" fill="none" xmlns="http://www.w3.org/2000/svg">
  <defs>
    <linearGradient id="borderGrad" x1="0" y1="0" x2="1000" y2="280" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="#ff007f" />
      <stop offset="50%" stop-color="#7928ca" />
      <stop offset="100%" stop-color="#00dfd8" />
    </linearGradient>

    <linearGradient id="dividerGrad" x1="0" y1="36" x2="0" y2="244" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="#ff007f" stop-opacity="0" />
      <stop offset="50%" stop-color="#7928ca" stop-opacity="0.7" />
      <stop offset="100%" stop-color="#00dfd8" stop-opacity="0" />
    </linearGradient>

    <linearGradient id="scanGrad" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#00dfd8" stop-opacity="0" />
      <stop offset="50%" stop-color="#00dfd8" stop-opacity="0.08" />
      <stop offset="100%" stop-color="#00dfd8" stop-opacity="0" />
    </linearGradient>

    <radialGradient id="coreAura" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="#7928ca" stop-opacity="0.22" />
      <stop offset="60%" stop-color="#00dfd8" stop-opacity="0.05" />
      <stop offset="100%" stop-color="#0d1117" stop-opacity="0" />
    </radialGradient>

    <pattern id="hudGrid" width="28" height="28" patternUnits="userSpaceOnUse">
      <path d="M 28 0 L 0 0 0 28" fill="none" stroke="#30363d" stroke-width="0.6" opacity="0.32" />
    </pattern>

    <filter id="neonGlow" x="-40%" y="-40%" width="180%" height="180%">
      <feGaussianBlur stdDeviation="2.2" result="blur" />
      <feMerge>
        <feMergeNode in="blur" />
        <feMergeNode in="SourceGraphic" />
      </feMerge>
    </filter>

    <clipPath id="cardClip">
      <rect x="2" y="2" width="996" height="276" rx="14" />
    </clipPath>
  </defs>

  <style>
    .mono {{
      font-family: 'JetBrains Mono', 'Fira Code', 'SFMono-Regular', Consolas, 'Liberation Mono', Menlo, monospace;
    }}
    .sans {{
      font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif;
    }}
    .title {{
      font-size: 44px;
      font-weight: 800;
      letter-spacing: 3px;
    }}
    .subtitle {{
      font-size: 13px;
      font-weight: 600;
      letter-spacing: 2.6px;
      fill: #00dfd8;
    }}
    .sys-label {{
      font-size: 10.5px;
      letter-spacing: 2px;
      fill: #8b949e;
    }}
    .tagline-item {{
      font-size: 13px;
      fill: #e6edf3;
      opacity: 0;
      animation: cycleLine 16s ease-in-out infinite;
    }}
    .stat-label {{
      font-size: 9px;
      letter-spacing: 1.3px;
      fill: #8b949e;
    }}
    .stat-value {{
      font-size: 14px;
      font-weight: 700;
      fill: #ffffff;
    }}
    .signal-edge {{
      stroke-dasharray: 22 158;
      animation: pulseEdge 2.4s linear infinite;
    }}
    .node-halo {{
      opacity: 0.25;
      animation: nodePulse 3s ease-in-out infinite;
    }}
    .status-dot {{
      animation: statusBlink 2s ease-in-out infinite;
    }}
    .scan-bar {{
      animation: scanSweep 6.5s linear infinite;
    }}
    .radar-ring {{
      transform-origin: 765px 134px;
      animation: spinSlow 28s linear infinite;
    }}
    .glitch-pink {{
      opacity: 0;
      animation: glitchFlashA 7s infinite;
    }}
    .glitch-cyan {{
      opacity: 0;
      animation: glitchFlashB 7s infinite;
    }}

    @keyframes pulseEdge {{
      from {{ stroke-dashoffset: 180; }}
      to {{ stroke-dashoffset: 0; }}
    }}
    @keyframes nodePulse {{
      0%, 100% {{ opacity: 0.15; }}
      50% {{ opacity: 0.65; }}
    }}
    @keyframes statusBlink {{
      0%, 100% {{ opacity: 1; }}
      50% {{ opacity: 0.35; }}
    }}
    @keyframes scanSweep {{
      0% {{ transform: translateY(-45px); }}
      100% {{ transform: translateY(310px); }}
    }}
    @keyframes spinSlow {{
      from {{ transform: rotate(0deg); }}
      to {{ transform: rotate(360deg); }}
    }}
    @keyframes cycleLine {{
      0% {{ opacity: 0; transform: translateY(5px); }}
      3% {{ opacity: 1; transform: translateY(0); }}
      22% {{ opacity: 1; transform: translateY(0); }}
      25% {{ opacity: 0; transform: translateY(-5px); }}
      100% {{ opacity: 0; }}
    }}
    @keyframes glitchFlashA {{
      0%, 91%, 95%, 100% {{ opacity: 0; transform: translate(0, 0); }}
      92% {{ opacity: 0.7; transform: translate(-2.5px, 0.5px); }}
      93.5% {{ opacity: 0.45; transform: translate(2px, -0.5px); }}
    }}
    @keyframes glitchFlashB {{
      0%, 91%, 95%, 100% {{ opacity: 0; transform: translate(0, 0); }}
      92.5% {{ opacity: 0.7; transform: translate(2.5px, -0.5px); }}
      94% {{ opacity: 0.4; transform: translate(-1.5px, 0.5px); }}
    }}
  </style>

  <!-- Base Canvas & Grid -->
  <g clip-path="url(#cardClip)">
    <rect x="2" y="2" width="996" height="276" rx="14" fill="#0d1117" />
    <rect x="2" y="2" width="996" height="276" fill="url(#hudGrid)" />
    <circle cx="765" cy="134" r="145" fill="url(#coreAura)" />
    <rect x="2" y="0" width="996" height="42" fill="url(#scanGrad)" class="scan-bar" />
  </g>

  <!-- Outer Neon Border -->
  <rect x="2" y="2" width="996" height="276" rx="14" stroke="url(#borderGrad)" stroke-width="1.5" />

  <!-- Corner HUD Brackets -->
  <path d="M 16 32 L 16 16 L 32 16" stroke="#ff007f" stroke-width="2" stroke-linecap="square" />
  <path d="M 968 16 L 984 16 L 984 32" stroke="#00dfd8" stroke-width="2" stroke-linecap="square" />
  <path d="M 16 248 L 16 264 L 32 264" stroke="#00dfd8" stroke-width="2" stroke-linecap="square" />
  <path d="M 968 264 L 984 264 L 984 248" stroke="#ff007f" stroke-width="2" stroke-linecap="square" />

  <!-- Left Panel: Status & Identity -->
  <circle cx="48" cy="42" r="4" fill="#00dfd8" filter="url(#neonGlow)" class="status-dot" />
  <text x="62" y="46" class="mono sys-label">SYS.ONLINE // NODE: PARAMAHUJA</text>

  <!-- Glitch-Shimmer Hero Title -->
  <text x="42" y="102" class="sans title glitch-pink" fill="#ff007f">PARAM AHUJA</text>
  <text x="42" y="102" class="sans title glitch-cyan" fill="#00dfd8">PARAM AHUJA</text>
  <text x="42" y="102" class="sans title" fill="#ffffff">PARAM AHUJA</text>

  <text x="44" y="130" class="mono subtitle">AI/ML ENGINEER  //  SYSTEMS BUILDER</text>

  <!-- Cycling Terminal Tagline Bar -->
  <rect x="42" y="148" width="490" height="34" rx="6" fill="#161b22" stroke="#30363d" stroke-width="1" />
  <rect x="42" y="148" width="3" height="34" rx="1.5" fill="#ff007f" />
  {taglines_svg}

  <!-- Live Telemetry Strip -->
  <!-- Card 1: Public Repos -->
  <rect x="42" y="198" width="115" height="48" rx="6" fill="#11161f" stroke="#262c36" stroke-width="1" />
  <rect x="42" y="198" width="115" height="2" rx="1" fill="#ff007f" />
  <text x="54" y="216" class="mono stat-label">PUBLIC REPOS</text>
  <text x="54" y="236" class="mono stat-value">{stats["repos"]}</text>

  <!-- Card 2: Hugging Face -->
  <rect x="167" y="198" width="115" height="48" rx="6" fill="#11161f" stroke="#262c36" stroke-width="1" />
  <rect x="167" y="198" width="115" height="2" rx="1" fill="#7928ca" />
  <text x="179" y="216" class="mono stat-label">HF ARTIFACTS</text>
  <text x="179" y="236" class="mono stat-value">{stats["hf_count"]}</text>

  <!-- Card 3: Latest Commit SHA -->
  <rect x="292" y="198" width="115" height="48" rx="6" fill="#11161f" stroke="#262c36" stroke-width="1" />
  <rect x="292" y="198" width="115" height="2" rx="1" fill="#00dfd8" />
  <text x="304" y="216" class="mono stat-label">LATEST SHA</text>
  <text x="304" y="236" class="mono stat-value" fill="#00dfd8">{stats["latest_sha"]}</text>

  <!-- Card 4: Last Sync -->
  <rect x="417" y="198" width="115" height="48" rx="6" fill="#11161f" stroke="#262c36" stroke-width="1" />
  <rect x="417" y="198" width="115" height="2" rx="1" fill="#7928ca" />
  <text x="429" y="216" class="mono stat-label">LAST SYNC</text>
  <text x="429" y="236" class="mono stat-value">{stats["sync_time"]}</text>

  <!-- Vertical Separator -->
  <line x1="560" y1="36" x2="560" y2="244" stroke="url(#dividerGrad)" stroke-width="1" />

  <!-- Right Panel: Animated Neural Network Core -->
  <circle cx="765" cy="134" r="98" fill="none" stroke="#7928ca" stroke-width="0.9" stroke-dasharray="6 8" opacity="0.28" class="radar-ring" />
  <g>
    {neural_svg}
  </g>
  <text x="765" y="252" text-anchor="middle" class="mono sys-label" opacity="0.75">WEIGHT TOPOLOGY: ACTIVE  |  SIGNAL: LIVE</text>
</svg>
'''


def main() -> None:
    stats = get_telemetry()
    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT_PATH.write_text(render_svg(stats), encoding="utf-8")
    print(f"Generated {OUTPUT_PATH} with stats: {stats}")


if __name__ == "__main__":
    main()