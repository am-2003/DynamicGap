# paths_for_figure.npz (T033): `np.load(...)`, 453 keys, all float32 except map_grid (uint8). Source: T029 tracks_all.pkl; script export_paths_t033.py
- `path__<run>__<stage>__ep<N>` (T,2) robot xy [m], 10 Hz, samples 0-3 dropped (first row = t 0.7 s after reset). run ∈ jazz_ff0, sun_ff0, sun_ff03, silverbolt_ff0_nodyn; stage v2..v11; N 0..4 (200 paths)
- `contact__<run>__<stage>__ep<N>` (k,2) robot xy at each contact start (t from t029/contacts_all.csv, interpolated); k=0 -> shape (0,2). 43 contacts total
- `pedocc__<stage>` (240,313) time-averaged peds per m², 0.1 m bins, Gaussian σ 0.4 m, pooled over all 4 runs (20 eps); rows = y. Same method as T039b ped_occ
- `pedocc_extent` (xmin,xmax,ymin,ymax) = (0, 31.3, 0, 24.05) -> `imshow(pedocc, origin="lower", extent=pedocc_extent)` (y bins are 0.1002 m, same as T039b)
- `peds_snap__<stage>` (n,2) ped xy at the median first-within-1.5 m time (jazz_ff0 + nodyn eps), taken from one nodyn episode
- `peds_snap_meta__<stage>` [nodyn episode, median t, sample t used, robot x, robot y, #eps that came within 1.5 m]
- `map_grid` (481,626) gru_learn occupancy: 0 free, 100 occupied, 255 unknown; row 0 = y=oy
- `map_meta` [res 0.05, ox 0, oy 0] -> extent (ox, ox+626*res, oy, oy+481*res)
- `start__<stage>`, `goal__<stage>` (2,) xy [m]
