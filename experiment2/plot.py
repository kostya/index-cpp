import colorsys
import matplotlib.colors as mcolors
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
from matplotlib.lines import Line2D

markdown = """
| Compiler | Backend | Flags | Compile (s) | Compile Mem (MB) | Binary Size (KB) | Run (s) | Geomean per test | Correctness |
|----------|---------|-------|-------------|------------------|------------------|---------|------------------|-------------|
| G++ | - | -O0 | 28.46 | 2372.1 | 12905.7 | 2811.6 | ×5.644 | OK |
| G++ | - | -O1 | 38.06 | 2521.9 | 2917.6 | 457.9 | ×1.185 | OK |
| G++ | - | -O2 | 59.49 | 2556.9 | 3048.5 | 390.0 | ×1.060 | OK |
| G++ | - | -O3 | 70.1 | 2545.0 | 3401.8 | 361.7 | ×1.000 | OK |
| CLANG++ | LLVM | -O0 | 11.83 | 1090.0 | 11943.0 | 3191.7 | ×6.192 | OK |
| CLANG++ | LLVM | -O1 | 23.55 | 1113.8 | 2887.5 | 439.7 | ×1.120 | OK |
| CLANG++ | LLVM | -O2 | 29.44 | 1112.5 | 3072.6 | 387.1 | ×1.027 | OK |
| CLANG++ | LLVM | -O3 | 30.86 | 1112.2 | 3240.2 | 382.5 | ×1.012 | OK |
| URC | GM | -O0 | 3.66 | 984.1 | 13368.4 | 2431.1 | ×4.799 | OK |
| URC | GM | -O1 | 5.22 | 962.5 | 3372.3 | 479.7 | ×1.200 | OK |
| URC | GM | -O2 | 5.99 | 960.4 | 3280.2 | 414.5 | ×1.092 | OK |
| URC | GM | -O3 | 7.13 | 960.8 | 3379.8 | 391.3 | ×1.043 | OK |
| CIRCLE | - | -O0 | 4.16 | 1594.9 | 9117.1 | 2809.4 | ×4.684 | OK |
| CIRCLE | - | -O3 | 17.97 | 1626.5 | 3053.7 | 396.2 | ×1.044 | OK |
| FTLC | - | -O0 | 0.5 | 381.1 | 2498.0 | 1465.7 | ×2.911 | OK |
| FTLC | - | -O3 | 0.75 | 460.6 | 2368.2 | 394.1 | ×0.965 | OK |
| CWK | - | -O0 | 12.84 | 22.8 | 11932.7 | 3171.1 | ×6.122 | OK |
| CWK | - | -O1 | 10.87 | 22.9 | 5512.8 | 459.2 | ×1.136 | OK |
| CWK | - | -O2 | 11.21 | 23.3 | 5739.7 | 403.3 | ×1.044 | OK |
| CWK | - | -O3 | 11.33 | 22.5 | 5929.5 | 395.7 | ×1.029 | OK |
"""

COMPILER_BASE_COLORS = {
    'G++':     '#E74C3C',
    'CLANG++': '#F39C12',
    'URC':   '#1ABC9C',
    'CIRCLE':  '#9B59B6',
    'FTLC':    '#3498DB',
}
FALLBACK_COLORS = ['#2ECC71', '#E84393', '#00CEC9', '#FD79A8', '#6C5CE7']

FLAG_LIGHTNESS_SCALE = {
    '-O0': 1.38,
    '-O1': 1.18,
    '-O2': 1.00,
    '-O3': 0.82,
}

def get_shaded_color(compiler: str, flags: str) -> str:
    if compiler not in COMPILER_BASE_COLORS:
        idx = len(COMPILER_BASE_COLORS) % len(FALLBACK_COLORS)
        COMPILER_BASE_COLORS[compiler] = FALLBACK_COLORS[idx]

    base_hex = COMPILER_BASE_COLORS[compiler]
    r, g, b = mcolors.to_rgb(base_hex)
    h, l, s = colorsys.rgb_to_hls(r, g, b)

    scale = FLAG_LIGHTNESS_SCALE.get(flags, 1.0)
    new_l = max(0.22, min(0.82, l * scale))
    new_r, new_g, new_b = colorsys.hls_to_rgb(h, new_l, s)
    return mcolors.to_hex((new_r, new_g, new_b))


lines = markdown.strip().split('\n')
records = []

for line in lines[2:]:
    parts = [p.strip() for p in line.split('|') if p.strip()]
    if len(parts) < 9:
        continue
    compiler, backend, flags_str = parts[0], parts[1], parts[2]
    try:
        compile_time = float(parts[3])
        runtime = float(parts[6])
        geomean = float(parts[7].lstrip('×x'))
    except ValueError:
        continue
    correctness = parts[8]

    label_parts = [compiler]
    if backend and backend != '-':
        label_parts.append(backend)
    if flags_str and flags_str != '-':
        label_parts.append(flags_str)
    base_name = ' '.join(label_parts)
    bar_name = base_name if correctness == 'OK' else f'{base_name} ({correctness})'

    records.append({
        'base_name': base_name,
        'bar_name': bar_name,
        'compile': compile_time,
        'runtime': runtime,
        'geomean': geomean,
        'color': get_shaded_color(compiler, flags_str),
        'ok': correctness == 'OK',
    })


def pareto_front(points):
    ordered = sorted(points, key=lambda p: (p[1], p[2]))
    front, best_y = [], float('inf')
    for p in ordered:
        if p[2] < best_y:
            front.append(p)
            best_y = p[2]
    return front

scatter_data = [(r['base_name'], r['compile'], r['runtime']) for r in records]
pareto = pareto_front(scatter_data)
px = [p[1] for p in pareto]
py = [p[2] for p in pareto]
print('Pareto front:', [n for n, _, _ in pareto])

fig1, ax = plt.subplots(figsize=(16, 10), dpi=100)
fig1.patch.set_facecolor('#1a1a2e')
ax.set_facecolor('#1a1a2e')

for r in records:
    ax.scatter(r['compile'], r['runtime'], c=r['color'], s=115,
               edgecolors='white', linewidth=0.3, zorder=5)

ax.set_yscale('log')
ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda v, _: f'{v:g}'))
ax.yaxis.set_minor_formatter(mticker.NullFormatter())
ax.yaxis.set_major_locator(mticker.FixedLocator([325, 350, 375, 400, 425, 450, 500, 725, 1000, 2000, 3000]))
ax.set_ylim(300, 3400)
ax.set_xlim(-1, 77)

PARETO_COLOR = '#F1C40F'
ax.plot(px, py, linestyle='--', color=PARETO_COLOR,
        linewidth=1.6, alpha=0.9, zorder=4)
for x, y in zip(px, py):
    ax.scatter(x, y, s=110, facecolors='none',
               edgecolors=PARETO_COLOR, linewidth=2, zorder=5)

for i, r in enumerate(records):
    if i % 4 == 1:
        offset, va = (0, 14), 'bottom'
    else:
        offset, va = (0, -14), 'top'
    ax.annotate(
        r['base_name'],
        (r['compile'], r['runtime']),
        xytext=offset, textcoords="offset points",
        ha='center', va=va,
        fontsize=8, color='white',
        zorder=6,
    )

ax.set_xlabel('Compile time (seconds)', color='white', fontsize=14)
ax.set_ylabel('Runtime (seconds, log scale)', color='white', fontsize=14)
ax.tick_params(colors='white', labelsize=11)
ax.spines['bottom'].set_color('gray')
ax.spines['left'].set_color('gray')
ax.spines['top'].set_visible(False)
ax.spines['right'].set_visible(False)
ax.grid(True, alpha=0.15, color='white', which='major')

legend_elements = [
    Line2D([0], [0], marker='o', color='w', markerfacecolor=r['color'],
           markersize=10, label=r['base_name'])
    for r in records
]
legend_elements.append(Line2D([0], [0], linestyle='--', color=PARETO_COLOR,
                              linewidth=1.6, label='Pareto front'))

ax.legend(handles=legend_elements, loc='upper right', facecolor='#2d2d44',
          edgecolor='gray', labelcolor='white', fontsize=9, ncol=1)

ax.set_title('C++ compilers on index-cpp benchmark: compile time vs. runtime',
             color='white', fontsize=16, fontweight='bold', pad=25)

plt.tight_layout()
plt.savefig('experiment2_plot1.png', dpi=150, facecolor='#1a1a2e', bbox_inches='tight')
plt.close(fig1)


sorted_records = sorted(records, key=lambda r: r['geomean'], reverse=True)

names = [r['bar_name'] for r in sorted_records]
geomeans = [r['geomean'] for r in sorted_records]
compiles = [r['compile'] for r in sorted_records]
bar_colors = [r['color'] for r in sorted_records]

fig2, (ax1, ax2) = plt.subplots(1, 2, figsize=(16, 9), dpi=100, sharey=True)
fig2.patch.set_facecolor('#1a1a2e')

for ax in (ax1, ax2):
    ax.set_facecolor('#1a1a2e')
    ax.tick_params(colors='white', labelsize=11)
    ax.spines['bottom'].set_color('gray')
    ax.spines['left'].set_color('gray')
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)
    ax.grid(True, axis='x', alpha=0.15, color='white', zorder=0)

bars1 = ax1.barh(names, geomeans, color=bar_colors, edgecolor='white', linewidth=0.4, height=0.68, zorder=3)
ax1.axvline(1.0, color=PARETO_COLOR, linestyle='--', linewidth=1.4, alpha=0.85, zorder=4)
ax1.set_xlim(max(geomeans) * 1.18, 0)
ax1.xaxis.set_major_formatter(mticker.FuncFormatter(lambda v, _: f'×{v:g}'))
ax1.set_xlabel('Geomean per test (lower is better)', color='white', fontsize=12)
ax1.set_title('Runtime Geomean', color='white', fontsize=13, fontweight='bold', pad=12)

for bar, val, rec in zip(bars1, geomeans, sorted_records):
    if not rec['ok']:
        bar.set_hatch('//')
        bar.set_alpha(0.75)
    ax1.text(val + 0.08, bar.get_y() + bar.get_height() / 2, f'×{val:.3f}',
             va='center', ha='right', color='white', fontsize=9.5, fontweight='bold')

bars2 = ax2.barh(names, compiles, color=bar_colors, edgecolor='white', linewidth=0.4, height=0.68, zorder=3)
ax2.set_xlim(0, max(compiles) * 1.16)
ax2.xaxis.set_major_formatter(mticker.FuncFormatter(lambda v, _: f'{v:g}s'))
ax2.set_xlabel('Compile time in seconds (lower is better)', color='white', fontsize=12)
ax2.set_title('Compile Time', color='white', fontsize=13, fontweight='bold', pad=12)

for bar, val, rec in zip(bars2, compiles, sorted_records):
    if not rec['ok']:
        bar.set_hatch('//')
        bar.set_alpha(0.75)
    ax2.text(val + 0.8, bar.get_y() + bar.get_height() / 2, f'{val:.2f}s',
             va='center', ha='left', color='white', fontsize=9.5, fontweight='bold')

fig2.suptitle('C++ compilers on index-cpp benchmark: Runtime Geomean vs. Compile Time',
              color='white', fontsize=15, fontweight='bold', y=0.98)

plt.tight_layout()
plt.savefig('experiment2_butterfly.png', dpi=150, facecolor='#1a1a2e', bbox_inches='tight')
plt.close(fig2)
