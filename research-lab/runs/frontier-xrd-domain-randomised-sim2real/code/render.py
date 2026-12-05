"""GPU renderer for domain-randomised powder patterns (plan.md section 1).

Patterns are rendered on the benchmark grid: 2-theta 5-90 deg, step 0.01 deg, 8,501 points, max-normalised.
Every factor is drawn for every pattern regardless of the arm; a factor switched off is then overwritten with its
ideal value. So, for one seed, all arms see the same structures and the same draws (paired ablations).

Factors (plan.md table): 1 profile, 2 Cu K-alpha2, 3 zero shift, 4 background, 5 preferred orientation,
6 crystallite size, 7 impurity phase, 8 Poisson noise, 9 lattice scale, 10 measured range.
Arm "A": all on; "B": ideal simulation (all off); "C<k>": A with factor k off.

Implementation choices not fixed by the plan (deviations.md D2, before any training):
- Scherrer broadening beta joins the instrument pseudo-Voigt as FWHM = f_inst + beta and
  eta = (eta_inst * f_inst + beta) / (f_inst + beta): the Lorentzian share grows with beta.
- The impurity phase uses the same draws of every factor as the main phase (instrument, shift, scale, PO, size);
  each phase is normalised to its own maximum before mixing.
- Background degree 0 is a constant level equal to the drawn height.
"""
import math

import torch

LAM1, LAM2 = 1.540598, 1.544390
GRID0, STEP, NPTS = 5.0, 0.01, 8501
HALF_W = 300                     # +-3 deg window, in grid steps
ALL = tuple(range(1, 11))
LOWIDX = torch.tensor([(h, k, l) for h in (-1, 0, 1) for k in (-1, 0, 1) for l in (-1, 0, 1)
                       if (h, k, l) > (0, 0, 0)], dtype=torch.float32)   # 13 directions, one per +-pair


def factors_on(arm):
    if arm == "A":
        return set(ALL)
    if arm == "B":
        return set()
    if arm.startswith("C"):
        k = int(arm[1:])
        assert k in ALL
        return set(ALL) - {k}
    raise ValueError(arm)


class Renderer:
    def __init__(self, peaks, device="cuda"):
        """peaks: dict of numpy arrays from data/peaks/all.npz restricted to usable structures."""
        self.dev = device
        self.d = torch.as_tensor(peaks["d"], device=device)                     # N x P (0 = padding)
        self.I = torch.as_tensor(peaks["I"], device=device)                     # N x P
        self.hkl = torch.as_tensor(peaks["hkl"].astype("float32"), device=device)  # N x P x 3
        self.rec = torch.as_tensor(peaks["recip"], device=device)               # N x 3 x 3
        self.grid = GRID0 + STEP * torch.arange(NPTS, device=device, dtype=torch.float32)
        self.off = torch.arange(-HALF_W, HALF_W + 1, device=device)
        self.lowidx = LOWIDX.to(device)

    # ---- draws -------------------------------------------------------------------------------------------------
    def draw(self, B, g):
        u = lambda *s: torch.rand(*s, device=self.dev, generator=g)  # noqa: E731
        D = {
            "f0": 0.04 + 0.21 * u(B), "a": u(B), "eta": u(B),                         # 1
            "k2": torch.ones(B, device=self.dev), "rho": 0.45 + 0.10 * u(B),             # 2
            "shift": -0.15 + 0.30 * u(B),                                              # 3
            "bg_deg": torch.randint(0, 5, (B,), device=self.dev, generator=g),          # 4
            "bg_coef": torch.randn(B, 5, device=self.dev, generator=g),
            "bg_h": 0.3 * u(B), "hump_on": (u(B) < 0.5).float(), "hump_c": 15 + 20 * u(B),
            "hump_w": 5 + 10 * u(B), "hump_h": 0.25 * u(B),
            "po_r": 0.6 + 0.8 * u(B), "po_dir": torch.randint(0, 13, (B,), device=self.dev, generator=g),  # 5
            "size_nm": torch.exp(math.log(5) + (math.log(200) - math.log(5)) * u(B)),  # 6
            "imp_on": (u(B) < 0.5).float(), "imp_w": 0.3 * u(B),                       # 7
            "counts": torch.exp(math.log(100) + (math.log(1e5) - math.log(100)) * u(B)),  # 8
            "scale": 0.97 + 0.04 * u(B),                                               # 9
            "rng_on": (u(B) < 0.5).float(), "rng_a": 5 + 10 * u(B), "rng_b": 60 + 30 * u(B),  # 10
            "gen": g,
        }
        return D

    @staticmethod
    def apply_arm(D, on):
        B = D["f0"].shape[0]
        z, o = torch.zeros_like(D["f0"]), torch.ones_like(D["f0"])
        if 1 not in on:
            D["f0"], D["a"], D["eta"] = 0.10 * o, z.clone(), 0.5 * o
        if 2 not in on:
            D["k2"] = z.clone()
        if 3 not in on:
            D["shift"] = z.clone()
        D["bg_active"] = 4 in on
        if 5 not in on:
            D["po_r"] = o.clone()
        D["size_active"] = 6 in on
        if 7 not in on:
            D["imp_on"] = z.clone()
        D["noise_active"] = 8 in on
        if 9 not in on:
            D["scale"] = o.clone()
        if 10 not in on:
            D["rng_on"] = z.clone()
        return D

    # ---- rendering ---------------------------------------------------------------------------------------------
    def _phase(self, idx, D):
        """Render one phase per pattern (structures idx), normalised to its maximum. Returns B x NPTS."""
        B = idx.shape[0]
        d = self.d[idx] * D["scale"][:, None]                       # factor 9
        I = self.I[idx].clone()
        valid = self.d[idx] > 0
        # factor 5: March-Dollase with the first listed hkl of each peak
        R = self.rec[idx]                                             # B x 3 x 3
        gvec = torch.einsum("bpi,bij->bpj", self.hkl[idx], R)
        H = torch.einsum("bi,bij->bj", self.lowidx[D["po_dir"]], R)
        cos = (gvec * H[:, None, :]).sum(-1) / (gvec.norm(dim=-1) * H.norm(dim=-1)[:, None] + 1e-12)
        cos2 = cos.clamp(-1, 1) ** 2
        r = D["po_r"][:, None]
        I = I * (r ** 2 * cos2 + (1 - cos2) / r) ** -1.5
        tts, ints = [], []
        for lam, w in ((LAM1, torch.ones_like(D["rho"])), (LAM2, D["rho"] * D["k2"])):
            s = lam / (2 * d.clamp(min=1e-6))
            ok = valid & (s < 1)
            tt = torch.rad2deg(2 * torch.asin(s.clamp(max=0.999999))) + D["shift"][:, None]   # factor 3
            tts.append(tt)
            ints.append(torch.where(ok, I * w[:, None], torch.zeros_like(I)))
        tt = torch.cat(tts, 1)
        it = torch.cat(ints, 1)
        th = torch.deg2rad(tt / 2)
        f_inst = D["f0"][:, None] * (1 + D["a"][:, None] * torch.tan(th))                  # factor 1
        if D["size_active"]:                                                               # factor 6
            beta = torch.rad2deg(0.9 * LAM1 / (D["size_nm"][:, None] * 10 * torch.cos(th)))
        else:
            beta = torch.zeros_like(f_inst)
        fw = f_inst + beta
        eta = (D["eta"][:, None] * f_inst + beta) / fw
        # windowed pseudo-Voigt, scatter-added onto the grid; only real peaks whose window touches the grid
        keep = (it > 0) & (tt > GRID0 - HALF_W * STEP) & (tt < GRID0 + (NPTS - 1 + HALF_W) * STEP)
        bi, qi = keep.nonzero(as_tuple=True)
        tt_k, it_k, hw_k, e_k = tt[bi, qi], it[bi, qi], (fw / 2)[bi, qi], eta[bi, qi]
        c = torch.round((tt_k - GRID0) / STEP).long()
        frac = GRID0 + STEP * c.float() - tt_k
        x = frac[:, None] + STEP * self.off[None, :].float()                             # K x W
        u = (x / hw_k[:, None]) ** 2
        prof = it_k[:, None] * (e_k[:, None] / (math.pi * hw_k[:, None]) / (1 + u)
                                + (1 - e_k[:, None]) * (math.sqrt(math.log(2) / math.pi) / hw_k[:, None])
                                * torch.exp(-math.log(2) * u))
        # area-normalised pseudo-Voigt: each peak's integrated intensity equals its stick intensity
        pos = c[:, None] + self.off[None, :]
        inside = (pos >= 0) & (pos < NPTS)
        prof = prof * inside
        flat = bi[:, None] * NPTS + pos.clamp(0, NPTS - 1)
        out = torch.zeros(B * NPTS, device=self.dev)
        out.index_add_(0, flat.reshape(-1), prof.reshape(-1))
        out = out.view(B, NPTS)
        return out / out.amax(1, keepdim=True).clamp(min=1e-12)

    def render(self, idx, D, imp_idx=None):
        y = self._phase(idx, D)
        if imp_idx is not None and float(D["imp_on"].sum()) > 0:                         # factor 7
            yi = self._phase(imp_idx, D)
            y = y + (D["imp_on"] * D["imp_w"])[:, None] * yi
        y = y / y.amax(1, keepdim=True).clamp(min=1e-12)
        if D["bg_active"]:                                                                 # factor 4
            xg = (self.grid - 47.5) / 42.5
            T = [torch.ones_like(xg), xg]
            for _ in range(3):
                T.append(2 * xg * T[-1] - T[-2])
            T = torch.stack(T)                                                              # 5 x NPTS
            deg = D["bg_deg"]
            mask = (torch.arange(5, device=self.dev)[None, :] <= deg[:, None]).float()
            p = (D["bg_coef"] * mask) @ T                                                   # B x NPTS
            ptp = p.amax(1, keepdim=True) - p.amin(1, keepdim=True)
            bg = torch.where(deg[:, None] == 0, D["bg_h"][:, None].expand_as(p),
                             (p - p.amin(1, keepdim=True)) / ptp.clamp(min=1e-12) * D["bg_h"][:, None])
            sig = D["hump_w"][:, None] / (2 * math.sqrt(2 * math.log(2)))
            hump = D["hump_h"][:, None] * torch.exp(-0.5 * ((self.grid[None, :] - D["hump_c"][:, None]) / sig) ** 2)
            y = y + bg + D["hump_on"][:, None] * hump
        if D["noise_active"]:                                                              # factor 8
            lamb = y / y.amax(1, keepdim=True).clamp(min=1e-12) * D["counts"][:, None]
            y = torch.poisson(lamb, generator=D["gen"])
        rng = D["rng_on"] > 0                                                              # factor 10
        if bool(rng.any()):
            keep = (self.grid[None, :] >= D["rng_a"][:, None]) & (self.grid[None, :] <= D["rng_b"][:, None])
            y = torch.where(rng[:, None] & ~keep, torch.zeros_like(y), y)
        return y / y.amax(1, keepdim=True).clamp(min=1e-12)
