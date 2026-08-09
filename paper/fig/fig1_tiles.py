import numpy as np
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon, Wedge

plt.rcParams.update({
    "font.family": "serif",
    "font.serif": ["Computer Modern", "DejaVu Serif", "Times New Roman"],
    "mathtext.fontset": "cm",
    "figure.dpi": 300,
    "text.usetex": False
})

def get_decagon():
    theta = np.linspace(0, 2*np.pi, 10, endpoint=False) + np.pi/5
    v = np.column_stack([np.cos(theta), np.sin(theta)])
    return v - np.mean(v, axis=0)

def get_pentagon():
    theta = np.linspace(0, 2*np.pi, 5, endpoint=False) + np.pi/2
    v = np.column_stack([np.cos(theta), np.sin(theta)])
    return v - np.mean(v, axis=0)

def get_rhombus():
    a72 = np.radians(72)
    v = np.array([[0,0], [1,0], [1+np.cos(a72), np.sin(a72)], [np.cos(a72), np.sin(a72)]])
    return v - np.mean(v, axis=0)

def get_elongated_hexagon():
    a36, a72, a216 = np.radians(36), np.radians(72), np.radians(216)
    v0, v1 = np.array([0.,0.]), np.array([1.,0.])
    v2 = v1 + np.array([np.cos(a36), np.sin(a36)])
    v3 = v2 + np.array([np.cos(a72), np.sin(a72)])
    v4 = v3 + np.array([-1., 0.])
    v5 = v4 + np.array([np.cos(a216), np.sin(a216)])
    v = np.array([v0, v1, v2, v3, v4, v5])
    return v - np.mean(v, axis=0)

def get_bowtie():
    dy, dx = np.sin(np.radians(72)), np.cos(np.radians(72))
    v0 = np.array([-0.5, dy/2])
    v1 = np.array([0.5, dy/2])
    v2 = v1 + np.array([-dx, -dy])
    v3 = v2 + np.array([dx, -dy])
    v4 = v3 + np.array([-1.0, 0.])
    v5 = v4 + np.array([dx, dy])
    v = np.array([v0, v1, v2, v3, v4, v5])
    return v - np.mean(v, axis=0)

def draw_angle_wedge(ax, vertex, p1, p2, radius=0.22, color='#334155', fill_color='#CBD5E1'):
    v1, v2 = p1 - vertex, p2 - vertex
    angle1 = np.degrees(np.arctan2(v1[1], v1[0])) % 360
    angle2 = np.degrees(np.arctan2(v2[1], v2[0])) % 360
    sweep = (angle2 - angle1) % 360
    if sweep > 180:
        angle1, angle2 = angle2, angle1
        sweep = 360 - sweep
        
    wedge = Wedge(vertex, r=radius, theta1=angle1, theta2=angle1+sweep,
                  facecolor=fill_color, alpha=0.35, edgecolor=color, lw=0.75, zorder=3)
    ax.add_patch(wedge)

tiles = [
    {
        "label": "(a)", "name": "Decagon",
        "tuple_str": r"$(4, 4, 4, 4, 4, 4, 4, 4, 4, 4)$",
        "verts": get_decagon(), "angles": [144] * 10,
        "fill": "#F1F5F9", "edge": "#0F172A", "arc_fill": "#CBD5E1"
    },
    {
        "label": "(b)", "name": "Pentagon",
        "tuple_str": r"$(3, 3, 3, 3, 3)$",
        "verts": get_pentagon(), "angles": [108] * 5,
        "fill": "#F1F5F9", "edge": "#0F172A", "arc_fill": "#CBD5E1"
    },
    {
        "label": "(c)", "name": "Rhombus",
        "tuple_str": r"$(2, 3, 2, 3)$",
        "verts": get_rhombus(), "angles": [72, 108, 72, 108],
        "fill": "#F1F5F9", "edge": "#0F172A", "arc_fill": "#CBD5E1"
    },
    {
        "label": "(d)", "name": "Elongated hexagon",
        "tuple_str": r"$(2, 4, 4, 2, 4, 4)$",
        "verts": get_elongated_hexagon(), "angles": [72, 144, 144, 72, 144, 144],
        "fill": "#F1F5F9", "edge": "#0F172A", "arc_fill": "#CBD5E1"
    },
    {
        "label": "(e)", "name": "Bowtie",
        "tuple_str": r"$(2, 2, 6, 2, 2, 6)$",
        "verts": get_bowtie(), "angles": [72, 72, 216, 72, 72, 216],
        "fill": "#F1F5F9", "edge": "#0F172A", "arc_fill": "#CBD5E1"
    }
]

fig, axes = plt.subplots(1, 5, figsize=(14, 4.2))

for ax, tile in zip(axes, tiles):
    verts = tile["verts"]
    n = len(verts)
    
    poly = Polygon(
        verts,
        facecolor=tile["fill"],
        edgecolor=tile["edge"],
        linewidth=1.15,
        joinstyle="round",
        zorder=2
    )
    ax.add_patch(poly)
    
    for i in range(n):
        v_curr = verts[i]
        v_prev = verts[(i - 1) % n]
        v_next = verts[(i + 1) % n]
        deg = tile["angles"][i]
        
        # Draw arc wedge
        r_arc = 0.20 if deg != 216 else 0.16
        draw_angle_wedge(ax, v_curr, v_prev, v_next, radius=r_arc, color="#334155", fill_color=tile["arc_fill"])
        
        # Calculate bisector direction
        u_prev = (v_prev - v_curr) / np.linalg.norm(v_prev - v_curr)
        u_next = (v_next - v_curr) / np.linalg.norm(v_next - v_curr)
        bisector = u_prev + u_next
        norm_b = np.linalg.norm(bisector)
        
        if norm_b < 1e-6 or deg > 180:
            bisector = - (u_prev + u_next)
            norm_b = np.linalg.norm(bisector)
        bisector = bisector / norm_b if norm_b > 1e-6 else np.array([0, 1])
        
        # Customized label placement rules:
        if tile["name"] == "Bowtie" and deg == 216:
            # Shift 216° horizontally OUTSIDE the waist pinch point to eliminate clash
            # Left waist (i=2): push left (x < 0)
            # Right waist (i=5): push right (x > 0)
            sign_x = -1.0 if v_curr[0] < 0 else 1.0
            pos = v_curr + np.array([sign_x * 0.42, 0.0])
        elif tile["name"] == "Decagon":
            # Radius offset scaled precisely inside the decagon
            pos = v_curr + bisector * 0.32
        else:
            # Optimal proportional offset for pentagon, rhombus, elongated hexagon
            pos = v_curr + bisector * 0.35
            
        fontsize = 7.0 if n == 10 else 8.0
        ax.text(
            pos[0], pos[1],
            f"${deg}^\\circ$",
            fontsize=fontsize,
            color="#0F172A",
            ha="center", va="center",
            zorder=5
        )
        
    ax.set_aspect("equal")
    ax.axis("off")
    
    ax.set_xlim(-1.45, 1.45)
    ax.set_ylim(-2.25, 1.45)
    
    ax.text(
        0, -1.45,
        f"{tile['label']} {tile['name']}",
        fontsize=11,
        ha="center", va="top",
        color="#0F172A",
        fontfamily="serif"
    )
    ax.text(
        0, -1.95,
        tile["tuple_str"],
        fontsize=10.5,
        ha="center", va="top",
        color="#0F172A"
    )

plt.subplots_adjust(wspace=0.15)
plt.savefig("quasicrystal_tiles_perfect_labels.png", dpi=300, bbox_inches="tight")
plt.savefig("quasicrystal_tiles_perfect_labels.pdf", bbox_inches="tight")
print("Saved perfect labels figure.")