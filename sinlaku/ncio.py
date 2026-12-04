"""Minimal, dependency-tolerant netCDF reader.

`File(path).read(name)` returns a float64 array with _FillValue/missing_value -> NaN and
scale_factor/add_offset applied (valid_min/valid_max are NOT applied), and character arrays
as raw bytes. `File(path).vars[name]["attrs"]` holds the variable attributes.

Backends, in order: netCDF4 (recommended) -> scipy (NetCDF-3 only) -> a ctypes HDF5 reader
(only used where neither library can be installed).
"""
import numpy as np

try:
    import netCDF4 as _nc4
except ImportError:  # pragma: no cover
    _nc4 = None


def _apply(out, attrs):
    for k in ("_FillValue", "missing_value"):
        if k in attrs and attrs[k] is not None and not isinstance(attrs[k], str):
            for f in np.atleast_1d(attrs[k]):
                out[out == f] = np.nan
    if "scale_factor" in attrs:
        out = out * float(np.atleast_1d(attrs["scale_factor"])[0])
    if "add_offset" in attrs:
        out = out + float(np.atleast_1d(attrs["add_offset"])[0])
    return out


class _NC4File:
    def __init__(self, path):
        self.ds = _nc4.Dataset(str(path))
        self.vars = {}

        def walk(g, prefix=""):
            for k, v in g.variables.items():
                self.vars[prefix + k] = dict(shape=v.shape, attrs={a: v.getncattr(a) for a in v.ncattrs()}, obj=v)
            for gk, gg in g.groups.items():
                walk(gg, prefix + gk + "/")
        walk(self.ds)

    def read(self, name, raw=False):
        v = self.vars[name]["obj"]
        v.set_auto_maskandscale(False)
        v.set_auto_chartostring(False)
        a = v[...]
        a = np.asarray(a)
        if a.dtype.kind in "SUO":
            return a
        out = a.astype(np.float64)
        return out if raw else _apply(out, self.vars[name]["attrs"])


class _ScipyFile:
    def __init__(self, path):
        import scipy.io
        self.ds = scipy.io.netcdf_file(str(path), "r", mmap=False)
        self.vars = {k: dict(shape=v.shape, attrs={a: (b.decode() if isinstance(b, bytes) else b)
                                                  for a, b in v._attributes.items()})
                     for k, v in self.ds.variables.items()}

    def read(self, name, raw=False):
        a = np.array(self.ds.variables[name].data)
        if a.dtype.kind in "SUO":
            return a
        out = a.astype(np.float64)
        return out if raw else _apply(out, self.vars[name]["attrs"])


def File(path):
    path = str(path)
    if _nc4 is not None:
        return _NC4File(path)
    with open(path, "rb") as fh:
        magic = fh.read(4)
    if magic[:3] == b"CDF":
        return _ScipyFile(path)
    from ._h5ctypes import File as H5File   # fallback for NetCDF-4/HDF5 without netCDF4/h5py
    return H5File(path)
