# T048: preview of the new scenarios (robot start/goal, ped spawns + first leg; clones/new peds in red). Runs in il_aditya.
import sys, json, glob, os, math
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
src, new, out = sys.argv[1:4]
fs = sorted([f for f in glob.glob(os.path.join(new, '*.json')) if 'summary' not in f]); fig, axs = plt.subplots(2, 4, figsize=(24, 10)); axs = axs.ravel()
for ax, f in zip(axs, fs):
    n = os.path.basename(f)[:-5]; s = json.load(open(f)); base = n.rsplit('_', 1)[0]
    so = {p['name'] for p in json.load(open(os.path.join(src, base + '.json')))['obstacles']['dynamic']}
    for p in s['obstacles']['dynamic']:
        c = 'r' if p['name'] not in so else '0.5'; x, y = p['pos'][:2]; w = p['waypoints'][1 if len(p['waypoints']) > 1 and math.hypot(p['waypoints'][0][0]-x, p['waypoints'][0][1]-y) < 0.3 else 0]
        ax.plot(x, y, 'o', color=c, ms=4); ax.annotate('', (w[0], w[1]), (x, y), arrowprops=dict(arrowstyle='->', color=c, lw=0.6, alpha=0.6))
    S, G = s['robots'][0]['start'], s['robots'][0]['goal']
    ax.plot([S[0], G[0]], [S[1], G[1]], 'b-'); ax.plot(*S[:2], 'bs'); ax.plot(*G[:2], 'g*', ms=14)
    ax.add_patch(plt.Circle(G[:2], 3.0, fill=False, ls='--', color='g'))
    ax.set_xlim(0, 31.3); ax.set_ylim(0, 24); ax.set_aspect('equal'); ax.set_title(n, fontsize=9)
for ax in axs[len(fs):]: ax.axis('off')
plt.tight_layout(); plt.savefig(out, dpi=70)
