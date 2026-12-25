"""Kibo (JPM) geometry for the offline simulator: distance from the station's collision mesh.

The mesh is JAXA's jpm.dae (scale 1.0858), placed in our (iss_body / dock) frame:
ours = (-3.47656 - u_y, 10.935894 - u_x, 5.643621 - u_z), u = (10.9358938, -2.3364698, 4.8505872) + diag(-1, 1, -1) * s * v.
A distance grid (4 cm) is cached in sim/data/; exact distance and surface normal are computed near the walls.
"""
import os
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
MESH = os.environ.get("JPM_DAE", "/home/claude/ext/int-ball2_simulator/Int-Ball2_platform_simulator/src/platform_sim/"
                      "description/media/meshes/iss/jpm.dae")
CACHE = os.path.join(HERE, "data", "jpm_distance_grid.npz")
LO = np.array([-0.4, -1.3, -0.6])
HI = np.array([7.8, 1.3, 2.2])
STEP = 0.04
ROBOT_R = 0.100          # Int-Ball2 collision mesh: max radius 0.100 m


class Station(object):
    def __init__(self):
        try:
            import trimesh
            m = trimesh.load(MESH, force="mesh")
            v = np.asarray(m.vertices) * 1.0858
            faces = np.asarray(m.faces, dtype=np.int32)
            ux, uy, uz = 10.9358938 - v[:, 0], -2.3364698 + v[:, 1], 4.8505872 - v[:, 2]
            ours = np.stack([-3.47656 - uy, 10.935894 - ux, 5.643621 - uz], axis=1)
            self.mesh = trimesh.Trimesh(vertices=ours, faces=faces, process=False)
            self.query = trimesh.proximity.ProximityQuery(self.mesh)
        except ImportError:
            import xml.etree.ElementTree as ET
            self.query = None
            root = ET.parse(MESH).getroot()
            ns = {"c": root.tag.split("}")[0].strip("{")}
            mat_el = root.find(".//c:visual_scene//c:matrix", ns)
            mat = np.fromstring(mat_el.text, sep=" ").reshape(4, 4) if mat_el is not None else np.eye(4)
            mesh = root.find(".//c:mesh", ns)
            pos_id = mesh.find(".//c:vertices/c:input", ns).attrib["source"].lstrip("#")
            verts = np.fromstring(mesh.find(".//c:source[@id='%s']/c:float_array" % pos_id, ns).text, sep=" ").reshape(-1, 3)
            v = (verts.dot(mat[:3, :3].T) + mat[:3, 3]) * 1.0858
            ux, uy, uz = 10.9358938 - v[:, 0], -2.3364698 + v[:, 1], 4.8505872 - v[:, 2]
            ours = np.stack([-3.47656 - uy, 10.935894 - ux, 5.643621 - uz], axis=1)
            faces = np.vstack([
                np.fromstring(tri.find("c:p", ns).text, sep=" ", dtype=np.int32).reshape(-1, len(tri.findall("c:input", ns)))[:,
                    [int(inp.attrib["offset"]) for inp in tri.findall("c:input", ns) if inp.attrib["semantic"] == "VERTEX"][0]
                ].reshape(-1, 3)
                for tri in mesh.findall(".//c:triangles", ns)
            ])
            self._A = ours[faces[:, 0]]
            self._B = ours[faces[:, 1]]
            self._C = ours[faces[:, 2]]
            self._AB = self._B - self._A
            self._AC = self._C - self._A
            self._BC = self._C - self._B
            self._tmin = np.minimum(np.minimum(self._A, self._B), self._C)
            self._tmax = np.maximum(np.maximum(self._A, self._B), self._C)
        if os.path.exists(CACHE):
            self.grid = np.load(CACHE)["d"]
        else:
            axes = [np.arange(LO[k], HI[k] + 1e-9, STEP) for k in range(3)]
            P = np.stack(np.meshgrid(*axes, indexing="ij"), axis=-1).reshape(-1, 3)
            d = np.empty(len(P))
            for i in range(0, len(P), 20000):
                if self.query is not None:
                    _, d[i:i + 20000], _ = self.query.on_surface(P[i:i + 20000])
                else:
                    for j, pt in enumerate(P[i:i + 20000]):
                        d[i + j], _ = self._exact_numpy(pt)
            self.grid = d.reshape(len(axes[0]), len(axes[1]), len(axes[2])).astype(np.float32)
            np.savez_compressed(CACHE, d=self.grid)

    def _exact_numpy(self, p):
        p = np.asarray(p, dtype=np.float64)
        r = self.coarse(p) + 0.08
        mask = np.all((self._tmin <= p + r) & (self._tmax >= p - r), axis=1)
        if not np.any(mask):
            mask = slice(None)
        A, B, C = self._A[mask], self._B[mask], self._C[mask]
        AB, AC, BC = self._AB[mask], self._AC[mask], self._BC[mask]
        AP, BP, CP = p - A, p - B, p - C
        d1 = np.einsum("ij,ij->i", AB, AP)
        d2 = np.einsum("ij,ij->i", AC, AP)
        d3 = np.einsum("ij,ij->i", AB, BP)
        d4 = np.einsum("ij,ij->i", AC, BP)
        d5 = np.einsum("ij,ij->i", AB, CP)
        d6 = np.einsum("ij,ij->i", AC, CP)
        vc = d1 * d4 - d3 * d2
        vb = d5 * d2 - d1 * d6
        va = d3 * d6 - d5 * d4
        s = va + vb + vc
        inv = 1.0 / np.where(s != 0.0, s, 1.0)
        c = A + (vb * inv)[:, None] * AB + (vc * inv)[:, None] * AC
        m = (d1 <= 0.0) & (d2 <= 0.0)
        c[m] = A[m]
        m = (d3 >= 0.0) & (d4 <= d3)
        c[m] = B[m]
        m = (d6 >= 0.0) & (d5 <= d6)
        c[m] = C[m]
        m = (vc <= 0.0) & (d1 >= 0.0) & (d3 <= 0.0)
        if np.any(m):
            c[m] = A[m] + (d1[m] / np.maximum(d1[m] - d3[m], 1e-30))[:, None] * AB[m]
        m = (vb <= 0.0) & (d2 >= 0.0) & (d6 <= 0.0)
        if np.any(m):
            c[m] = A[m] + (d2[m] / np.maximum(d2[m] - d6[m], 1e-30))[:, None] * AC[m]
        m = (va <= 0.0) & ((d4 - d3) >= 0.0) & ((d5 - d6) >= 0.0)
        if np.any(m):
            num = d4[m] - d3[m]
            c[m] = B[m] + (num / np.maximum(num + (d5[m] - d6[m]), 1e-30))[:, None] * BC[m]
        diff = p - c
        d2_all = np.einsum("ij,ij->i", diff, diff)
        idx = int(np.argmin(d2_all))
        dist = float(np.sqrt(d2_all[idx]))
        return dist, (diff[idx] / dist if dist > 1e-9 else np.array([0.0, 0.0, 1.0]))

    def coarse(self, p):
        """Distance from the grid (nearest node): within about 3.5 cm of the true value."""
        i = np.clip(np.round((np.asarray(p) - LO) / STEP).astype(int), 0, np.array(self.grid.shape) - 1)
        return float(self.grid[i[0], i[1], i[2]])

    def exact(self, p):
        """(distance, unit normal pointing from the surface to p)."""
        if self.query is None:
            return self._exact_numpy(p)
        c, d, _ = self.query.on_surface(np.asarray([p]))
        n = np.asarray(p) - c[0]
        nn = np.linalg.norm(n)
        return float(d[0]), (n / nn if nn > 1e-9 else np.array([0.0, 0.0, 1.0]))

    def clearance(self, p):
        """Distance from the robot's surface to the station (negative = overlap), and the normal."""
        if self.coarse(p) > ROBOT_R + 0.12:
            return self.coarse(p) - ROBOT_R, None
        d, n = self.exact(p)
        return d - ROBOT_R, n
