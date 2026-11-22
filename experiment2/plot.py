import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
from matplotlib.lines import Line2D

markdown = """
| Compiler | Backend | Flags | Compile (s) | Run (s) | Status |
|----------|---------|-------|-------------|---------|--------|
| g++ | - | -O0 | 5.495 | 321.0726 | OK |
| g++ | - | -O1 | 6.7378 | 55.5328 | OK |
| g++ | - | -O2 | 9.7253 | 54.4196 | OK |
| g++ | - | -O3 | 10.5856 | 52.0241 | OK |
| clang++ | llvm | -O0 | 3.5856 | 340.9779 | OK |
| clang++ | llvm | -O1 | 5.9826 | 56.0572 | OK |
| clang++ | llvm | -O2 | 6.9327 | 53.4002 | OK |
| clang++ | llvm | -O3 | 7.0661 | 51.7786 | OK |
| cppgm | - | -O0 | 0.8386 | 276.008 | OK |
| cppgm | - | -O1 | 1.2037 | 59.9286 | OK |
| cppgm | - | -O2 | 1.3927 | 53.2522 | OK |
| cppgm | - | -O3 | 1.4753 | 50.4854 | OK |
| circle | - | -O0 | 0.8212 | 255.1383 | OK |
| circle | - | -O1 | 2.5578 | 55.7749 | OK |
| circle | - | -O2 | 2.5353 | 54.6463 | OK |
| circle | - | -O3 | 2.6374 | 53.8166 | OK |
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
        runtime = float(parts[4])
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
ax.yaxis.set_major_locator(mticker.FixedLocator([50, 60, 70, 80, 90, 100, 120, 140]))
ax.set_ylim(40, 400)

ax.set_xlim(0.5, 12.0)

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