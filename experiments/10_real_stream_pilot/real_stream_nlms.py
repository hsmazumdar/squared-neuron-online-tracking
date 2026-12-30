"""Paired chronological UCI Beijing PM2.5 forecasting pilot."""
import argparse
import hashlib
import io
import json
import platform
from pathlib import Path
from zipfile import ZipFile

import numpy as np
import pandas as pd

D = 16
I, J = np.triu_indices(D)
METHODS = ["persistence", "linear", "full", "joint", "shared_sep", "dual"]
WARM_END = np.datetime64("2014-03-01")
DEV_END = np.datetime64("2015-03-01")
STEPS = (.003, .03, .1, .3, .6)


def load(path):
    sites = []
    with ZipFile(path) as outer:
        inner = next((n for n in outer.namelist() if n.endswith(".zip")), None)
        with ZipFile(io.BytesIO(outer.read(inner))) if inner else ZipFile(path) as data:
            for name in sorted(data.namelist()):
                if not name.endswith(".csv") or "PRSA_Data" not in name:
                    continue
                df = pd.read_csv(data.open(name))
                site = df.station.iloc[0]
                df.index = pd.to_datetime(df[["year", "month", "day", "hour"]])
                df = df.sort_index().asfreq("h")
                t = df.index.to_numpy()
                pm = df["PM2.5"]
                obs = [pm.shift(lag) for lag in (0, 1, 2, 3, 6, 12, 24)]
                obs.extend(df[c] for c in ("TEMP", "PRES", "DEWP", "RAIN", "WSPM", "PM10", "NO2"))
                obs.extend((np.sin(2*np.pi*df.index.hour/24), np.cos(2*np.pi*df.index.hour/24)))
                x = np.asarray(obs, dtype=float).T
                current = pm.to_numpy()
                future = pm.shift(-1).to_numpy()
                delta = future - current
                split = np.searchsorted(t, [WARM_END, DEV_END])
                valid = np.isfinite(x).all(axis=1) & np.isfinite(delta)
                # Exclude boundary-crossing targets from tuning and fitting.
                valid[split-1] = False
                warm = valid & (np.arange(len(t)) < split[0])
                scale = np.maximum(x[warm].std(axis=0), 1e-8)
                x = np.nan_to_num(np.clip((x-x[warm].mean(axis=0))/scale, -6, 6))
                ys = delta[warm].std()
                sites.append((site, t, x, np.nan_to_num(delta / ys), valid, split, ys))
    if len(sites) != 12:
        raise ValueError(f"Expected all 12 stations, got {len(sites)}")
    return sites


def features(x):
    return np.concatenate((np.ones((*x.shape[:-1], 1)), x, x[..., I]*x[..., J]), axis=-1)


def ridge(x, y):
    return np.linalg.solve(x.T@x + np.eye(x.shape[1]), x.T@y)


def initialize(site, method, k):
    _, _, x, y, valid, split, _ = site
    x, y = x[:split[0]][valid[:split[0]]], y[:split[0]][valid[:split[0]]]
    q = features(x)
    if method == "linear":
        return ridge(q[:, :D+1], y)
    beta = ridge(q, y)
    if method == "full":
        return beta
    Q = np.zeros((D,D))
    Q[I,J] = beta[D+1:]
    Q = (Q+Q.T)/2
    eig, U = np.linalg.eigh(Q)
    W = U[:, np.argsort(np.abs(eig))[-k:]].T
    a = ridge(np.column_stack((q[:, :D+1], (x@W.T)**2)), y)
    return a, W


def run_site(site, method, k, grid):
    _, t, x, y, valid, (start, cutoff), ys = site
    n = len(grid)
    ma, mw = np.array(grid).T
    if method not in ("persistence", "linear", "full"):
        a0, w0 = initialize(site, method, k)
        a = np.tile(a0, (n, 1))
        W = np.tile(w0, (n, 1, 1))
    elif method != "persistence":
        b = np.tile(initialize(site, method, k), (n, 1))
    total = np.zeros((2, n))
    absolute = np.zeros_like(total)
    counts = np.zeros(2, dtype=int)
    for i in np.flatnonzero(valid & (np.arange(len(t)) >= start)):
        phase = int(i >= cutoff)
        # The t+1 target arrives before issuing the next hourly forecast.
        # Score this prediction before allowing that target to update the state.
        z = np.r_[1., x[i]]
        if method == "persistence":
            e = np.repeat(y[i], n)
        elif method in ("linear", "full"):
            f = z if method == "linear" else features(x[i])
            e = y[i]-b@f
            b += (ma*e/(1e-8+f@f))[:, None]*f
        else:
            p = W@x[i]
            g = np.column_stack((np.broadcast_to(z,(n,D+1)), p*p))
            e = y[i]-np.sum(a*g,axis=1)
            s = 2*a[:, D+1:]*p
            ga = 1e-8+np.sum(g*g,axis=1)
            gw = ga+(x[i]@x[i])*np.sum(s*s,axis=1)
            a += (ma*e/(ga if method == "dual" else gw))[:,None]*g
            W += (mw*e/gw)[:,None,None]*s[:,:,None]*x[i]
        total[phase] += (e*ys)**2
        absolute[phase] += abs(e*ys)
        counts[phase] += 1
    return total, absolute, counts


def main(dataset, out):
    out.mkdir(parents=True, exist_ok=False)
    sites = load(dataset)
    specs = [(m,k) for m in METHODS for k in ((2,4) if m in ("joint","shared_sep","dual") else (0,))]
    cache = {}
    configs = []
    for method,k in specs:
        grid = [(0.,0.)] if method=="persistence" else [(a,w) for a in STEPS
                for w in (STEPS if method in ("shared_sep","dual") else (a,))]
        print(f"Running {method} k={k} ({len(grid)} configurations)",flush=True)
        values = [run_site(site,method,k,grid) for site in sites]
        dev_mse = sum(v[0][0] for v in values) / sum(v[2][0] for v in values)
        selected = int(np.argmin(np.where(np.isfinite(dev_mse),dev_mse,np.inf)))
        if not np.isfinite(dev_mse[selected]):
            raise ValueError(f"No finite development score for {method} k={k}")
        configs.extend(dict(method=method,k=k,mu_a=a,mu_w=w,dev_rmse=float(np.sqrt(dev_mse[i])),
                            selected=i==selected) for i,(a,w) in enumerate(grid))
        cache[method,k] = (selected,grid[selected],values)
    rows=[]
    for (method,k),(idx,steps,values) in cache.items():
        for site,(sse,sae,n) in zip(sites,values):
            for phase,part in enumerate(("development","test")):
                rows.append(dict(station=site[0],method=method,k=k,mu_a=steps[0],mu_w=steps[1],
                                 split=part,n=n[phase],sse=sse[phase,idx],sae=sae[phase,idx]))
    frame=pd.DataFrame(rows)
    if not np.isfinite(frame[["sse","sae"]]).all().all():
        raise ValueError("A development-selected configuration diverged")
    summary=frame.groupby(["split","method","k"],as_index=False)[["n","sse","sae"]].sum()
    summary["rmse"]=np.sqrt(summary.sse/summary.n)
    summary["mae"]=summary.sae/summary.n
    frame["rmse"]=np.sqrt(frame.sse/frame.n)
    frame["mae"]=frame.sae/frame.n
    frame.to_csv(out/"per_station.csv",index=False)
    summary.to_csv(out/"summary.csv",index=False)
    pd.DataFrame(configs).to_csv(out/"development_grid.csv",index=False)
    manifest = dict(dataset_doi="10.24432/C5RK5G",sha256=hashlib.sha256(dataset.read_bytes()).hexdigest(),
                    python=platform.python_version(),numpy=np.__version__,pandas=pd.__version__,
                    prediction="PM2.5 at t+1, using PM2.5(t) as a skip and predicting a residual",
                    warm_end=str(WARM_END),development_end=str(DEV_END),grid=STEPS,
                    selection="minimum pooled development RMSE, separate per method and width",
                    test="chronological prequential, parameters continue to learn, step sizes frozen",
                    missing="scored and updated only on complete valid forecast-target pairs",
                    clipping="inputs standardized on first year and clipped to +/-6",
                    warm_start="per-station ridge; top-|eigenvalue| factors plus ridge refit",
                    station_count=len(sites))
    (out/"manifest.json").write_text(json.dumps(manifest,indent=2))
    print(summary[summary.split.eq("test")][["method","k","n","rmse","mae"]].to_string(index=False))


if __name__=="__main__":
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("dataset",type=Path)
    ap.add_argument("output",type=Path)
    a=ap.parse_args()
    main(a.dataset,a.output)
