import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
from matplotlib.lines import Line2D

markdown = """
| Compiler | Backend | Flags | Compile (s) | Compile Mem (MB) | Run (s) | Geomean per test | Mean per test | Correctness |
|----------|---------|-------|-------------|------------------|---------|------------------|---------------|-------------|
| g++ | - | -O0 | 28.51 | 2371.8 | 2828.2 | ×5.661 | ×7.819 | OK |
| g++ | - | -O1 | 38.00 | 2521.6 | 455.3 | ×1.183 | ×1.265 | OK |
| g++ | - | -O2 | 59.18 | 2556.5 | 388.5 | ×1.057 | ×1.077 | OK |
| g++ | - | -O3 | 69.96 | 2544.5 | 361.6 | ×1.000 | ×1.000 | OK |
| clang++ | LLVM | -O0 | 11.86 | 1084.2 | 3199.3 | ×6.226 | ×8.814 | OK |
| clang++ | LLVM | -O1 | 23.56 | 1107.5 | 437.1 | ×1.111 | ×1.209 | OK |
| clang++ | LLVM | -O2 | 29.39 | 1106.4 | 386.1 | ×1.024 | ×1.066 | OK |
| clang++ | LLVM | -O3 | 30.92 | 1106.8 | 379.8 | ×1.006 | ×1.049 | OK |
| cppgm | GM | -O0 | 3.67 | 942.7 | 2390.9 | ×4.766 | ×6.590 | OK |
| cppgm | GM | -O1 | 5.80 | 957.5 | 490.0 | ×1.215 | ×1.358 | OK |
| cppgm | GM | -O2 | 6.94 | 956.9 | 438.1 | ×1.123 | ×1.212 | OK |
| cppgm | GM | -O3 | 7.63 | 954.0 | 426.0 | ×1.086 | ×1.178 | OK |
| circle | - | -O0 | 4.28 | 1589.0 | 2368.2 | ×4.699 | ×6.521 | OK |
| circle | - | -O3 | 18.04 | 1627.3 | 396.1 | ×1.044 | ×1.099 | OK |
| ftlc | - | -O0 | 0.43 | 352.7 | 1466.3 | ×2.918 | ×4.090 | ERR[1/350] |
| ftlc | - | -O3 | 0.65 | 445.1 | 394.3 | ×0.965 | ×1.091 | ERR[1/350] |
"""

lines = markdown.strip().split('\n')
data = []
for line in lines[2:]:
    parts = [p.strip() for p in line.split('|') if p.strip()]
    if len(parts) < 6:
        continue
    compiler, backend, flags_str = parts[0], parts[1], parts[2]
    try:
        compile_time = float(parts[3])
        runtime = float(parts[5])
    except ValueError:
        continue
    label_parts = [compiler]
    if backend and backend != '-':
        label_parts.append(backend)
    if flags_str and flags_str != '-':
        label_parts.append(flags_str)
    name = ' '.join(label_parts)
    data.append((name, compile_time, runtime))

def pareto_front(points):
    ordered = sorted(points, key=lambda p: (p[1], p[2]))
    front, best_y = [], float('inf')
    for p in ordered:
        if p[2] < best_y:
            front.append(p)
            best_y = p[2]
    return front

pareto = pareto_front(data)
px = [p[1] for p in pareto]
py = [p[2] for p in pareto]
print('Pareto front:', [n for n, _, _ in pareto])

colors = [
    '#FF6B6B', '#FF8E8E',
    '#FFA07A', '#FFB347',
    '#E74C3C', '#E67E22',
    '#D35400', '#F39C12',
    '#4ECDC4', '#45B7AA',
    '#3AAFA0', '#2E8B7F',
    '#9B59B6', '#A569BD',
    '#B07CC6', '#8E44AD',
    '#2ECC71', '#27AE60',
    '#1ABC9C', '#16A085',
    '#3498DB', '#2980B9',
    '#F1C40F',
]

fig, ax = plt.subplots(figsize=(16, 10), dpi=100)
fig.patch.set_facecolor('#1a1a2e')
ax.set_facecolor('#1a1a2e')

x_coords = [item[1] for item in data]
y_coords = [item[2] for item in data]
labels = [name for name, _, _ in data]

for i, (x, y) in enumerate(zip(x_coords, y_coords)):
    ax.scatter(x, y, c=colors[i % len(colors)], s=110,
               edgecolors='white', linewidth=0.2, zorder=5)

ax.set_yscale('log')

ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda v, _: f'{v:g}'))
ax.yaxis.set_minor_formatter(mticker.NullFormatter())
ax.yaxis.set_major_locator(mticker.FixedLocator([350, 375, 400, 425, 450, 500, 725, 1000, 2000, 3000]))
ax.set_ylim(350, 3400)
ax.set_xlim(-1, 77)

PARETO_COLOR = '#F1C40F'
ax.plot(px, py, linestyle='--', color=PARETO_COLOR,
        linewidth=1.6, alpha=0.9, zorder=4)
for x, y in zip(px, py):
    ax.scatter(x, y, s=100, facecolors='none',
               edgecolors=PARETO_COLOR, linewidth=2, zorder=5)

for i, (x, y, label) in enumerate(zip(x_coords, y_coords, labels)):
    if i % 4 == 1:
        offset, va = (0, 14), 'bottom'
    else:
        offset, va = (0, -14), 'top'
    ax.annotate(
        label,
        (x, y),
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

legend_elements = []
for i, (name, _, _) in enumerate(data):
    legend_elements.append(Line2D([0], [0], marker='o', color='w',
                                  markerfacecolor=colors[i % len(colors)],
                                  markersize=10, label=name))
legend_elements.append(Line2D([0], [0], linestyle='--', color=PARETO_COLOR,
                              linewidth=1.6, label='Pareto front'))

ax.legend(handles=legend_elements, loc='upper right', facecolor='#2d2d44',
          edgecolor='gray', labelcolor='white', fontsize=9, ncol=1)

ax.set_title('C++ compilers on index-cpp benchmark: compile time vs. runtime',
             color='white', fontsize=16, fontweight='bold', pad=25)

plt.tight_layout()
plt.savefig('experiment2_plot1.png', dpi=150, facecolor='#1a1a2e', bbox_inches='tight')
plt.close(fig)