"""Fallback NetCDF-4/HDF5 reader via ctypes against libhdf5, used only when netCDF4 is not installed."""
import ctypes as C
import numpy as np

import ctypes.util, glob as _glob
_cands = [ctypes.util.find_library(n) for n in ("hdf5", "hdf5_serial")] + sorted(_glob.glob("/usr/lib/*/libhdf5_serial.so*")) + sorted(_glob.glob("/usr/lib/*/libhdf5.so*"))
_cands = [c for c in _cands if c]
if not _cands:
    raise ImportError("Install netCDF4 (pip install netCDF4); no HDF5 library found for the ctypes fallback.")
lib = C.CDLL(_cands[0])
hid = C.c_int64
herr = C.c_int
hsize = C.c_uint64
lib.H5open()
lib.H5Eset_auto2.argtypes = [C.c_int64, C.c_void_p, C.c_void_p]
lib.H5Eset_auto2(0, None, None)  # silence HDF5 error stack printing

def g(name):
    return hid.in_dll(lib, name).value

T_DOUBLE = g("H5T_NATIVE_DOUBLE_g")
T_C_S1 = g("H5T_C_S1_g")

for fn, res, args in [
    ("H5Fopen", hid, [C.c_char_p, C.c_uint, hid]),
    ("H5Fclose", herr, [hid]),
    ("H5Gopen2", hid, [hid, C.c_char_p, hid]),
    ("H5Gclose", herr, [hid]),
    ("H5Gget_info", herr, [hid, C.c_void_p]),
    ("H5Lget_name_by_idx", C.c_ssize_t, [hid, C.c_char_p, C.c_int, C.c_int, hsize, C.c_char_p, C.c_size_t, hid]),
    ("H5Oopen", hid, [hid, C.c_char_p, hid]),
    ("H5Oclose", herr, [hid]),
    ("H5Iget_type", C.c_int, [hid]),
    ("H5Dget_space", hid, [hid]),
    ("H5Dget_type", hid, [hid]),
    ("H5Dread", herr, [hid, hid, hid, hid, hid, C.c_void_p]),
    ("H5Sget_simple_extent_ndims", C.c_int, [hid]),
    ("H5Sget_simple_extent_dims", C.c_int, [hid, C.POINTER(hsize), C.POINTER(hsize)]),
    ("H5Sget_simple_extent_npoints", C.c_int64, [hid]),
    ("H5Sclose", herr, [hid]),
    ("H5Tget_class", C.c_int, [hid]),
    ("H5Tget_size", C.c_size_t, [hid]),
    ("H5Tis_variable_str", C.c_int, [hid]),
    ("H5Tcopy", hid, [hid]),
    ("H5Tset_size", herr, [hid, C.c_size_t]),
    ("H5Tclose", herr, [hid]),
    ("H5Aget_num_attrs", C.c_int, [hid]),
    ("H5Aopen_by_idx", hid, [hid, C.c_char_p, C.c_int, C.c_int, hsize, hid, hid]),
    ("H5Aget_name", C.c_ssize_t, [hid, C.c_size_t, C.c_char_p]),
    ("H5Aget_space", hid, [hid]),
    ("H5Aget_type", hid, [hid]),
    ("H5Aread", herr, [hid, hid, C.c_void_p]),
    ("H5Aclose", herr, [hid]),
]:
    f = getattr(lib, fn); f.restype = res; f.argtypes = args

H5T_STRING = 3
H5I_GROUP, H5I_DATASET = 2, 5


def _shape(space):
    nd = lib.H5Sget_simple_extent_ndims(space)
    if nd <= 0:
        return ()
    dims = (hsize * nd)()
    lib.H5Sget_simple_extent_dims(space, dims, None)
    return tuple(int(d) for d in dims)


def _attrs(obj):
    out = {}
    n = lib.H5Aget_num_attrs(obj)
    for i in range(n):
        a = lib.H5Aopen_by_idx(obj, b".", 0, 0, i, 0, 0)
        buf = C.create_string_buffer(512)
        lib.H5Aget_name(a, 512, buf)
        name = buf.value.decode()
        t = lib.H5Aget_type(a); sp = lib.H5Aget_space(a)
        npts = max(lib.H5Sget_simple_extent_npoints(sp), 1)
        try:
            if lib.H5Tget_class(t) == H5T_STRING:
                if lib.H5Tis_variable_str(t) > 0:
                    mt = lib.H5Tcopy(t)
                    arr = (C.c_char_p * npts)()
                    lib.H5Aread(a, mt, arr); lib.H5Tclose(mt)
                    val = [x.decode(errors="replace") if x else "" for x in arr]
                    val = val[0] if npts == 1 else val
                else:
                    sz = lib.H5Tget_size(t)
                    raw = C.create_string_buffer(sz * npts)
                    lib.H5Aread(a, t, raw)
                    val = raw.raw.rstrip(b"\0").decode(errors="replace")
            else:
                arr = np.zeros(npts, dtype=np.float64)
                if lib.H5Aread(a, T_DOUBLE, arr.ctypes.data) < 0:
                    val = None
                else:
                    val = arr[0] if npts == 1 else arr
        except Exception as e:  # noqa
            val = f"<err {e}>"
        out[name] = val
        lib.H5Sclose(sp); lib.H5Tclose(t); lib.H5Aclose(a)
    return out


class File:
    def __init__(self, path):
        self.fid = lib.H5Fopen(path.encode(), 0, 0)
        if self.fid < 0:
            raise IOError(path)
        self.vars = {}
        self._walk(b"/")
        root = lib.H5Gopen2(self.fid, b"/", 0)
        self.gattrs = _attrs(root)
        lib.H5Gclose(root)

    def _walk(self, path):
        grp = lib.H5Gopen2(self.fid, path, 0)
        info = (C.c_byte * 64)()
        lib.H5Gget_info(grp, info)
        # H5G_info_t: storage_type(int,4) pad, nlinks(hsize_t at offset 8)
        nlinks = C.c_uint64.from_buffer(info, 8).value
        for i in range(nlinks):
            buf = C.create_string_buffer(1024)
            lib.H5Lget_name_by_idx(grp, b".", 0, 0, i, buf, 1024, 0)
            name = buf.value
            full = (path.rstrip(b"/") + b"/" + name)
            o = lib.H5Oopen(self.fid, full, 0)
            typ = lib.H5Iget_type(o)
            if typ == H5I_GROUP:
                lib.H5Oclose(o); self._walk(full)
            elif typ == H5I_DATASET:
                sp = lib.H5Dget_space(o); t = lib.H5Dget_type(o)
                self.vars[full.decode().lstrip("/")] = dict(
                    shape=_shape(sp), cls=lib.H5Tget_class(t), size=lib.H5Tget_size(t), attrs=_attrs(o))
                lib.H5Sclose(sp); lib.H5Tclose(t); lib.H5Oclose(o)
            else:
                lib.H5Oclose(o)
        lib.H5Gclose(grp)

    def read(self, name, raw=False):
        """Read variable as float64 with fill->NaN and scale/offset applied (unless raw)."""
        v = self.vars[name]
        d = lib.H5Oopen(self.fid, name.encode(), 0)
        if v["cls"] == H5T_STRING:
            t = lib.H5Dget_type(d)
            n = int(np.prod(v["shape"])) if v["shape"] else 1
            if lib.H5Tis_variable_str(t) > 0:
                mt = lib.H5Tcopy(T_C_S1); lib.H5Tset_size(mt, C.c_size_t(-1).value)
                arr = (C.c_char_p * n)(); lib.H5Dread(d, mt, 0, 0, 0, arr); lib.H5Tclose(mt)
                out = np.array([x.decode(errors="replace") if x else "" for x in arr]).reshape(v["shape"])
            else:
                buf = C.create_string_buffer(v["size"] * n)
                lib.H5Dread(d, t, 0, 0, 0, buf)
                out = np.frombuffer(buf.raw, dtype=f"S{v['size']}").reshape(v["shape"])
            lib.H5Tclose(t); lib.H5Oclose(d)
            return out
        out = np.empty(v["shape"], dtype=np.float64)
        st = lib.H5Dread(d, T_DOUBLE, 0, 0, 0, out.ctypes.data)
        lib.H5Oclose(d)
        if st < 0:
            raise IOError(f"read failed {name}")
        if raw:
            return out
        a = v["attrs"]
        for k in ("_FillValue", "missing_value"):
            if k in a and a[k] is not None and not isinstance(a[k], str):
                fv = np.atleast_1d(a[k])
                for f in fv:
                    out[out == f] = np.nan
        if "scale_factor" in a:
            out = out * float(np.atleast_1d(a["scale_factor"])[0])
        if "add_offset" in a:
            out = out + float(np.atleast_1d(a["add_offset"])[0])
        return out

    def summary(self, show_attrs=("units", "long_name", "standard_name")):
        lines = []
        for k, v in self.vars.items():
            at = {x: v["attrs"][x] for x in show_attrs if x in v["attrs"]}
            lines.append(f"{k} {v['shape']} cls={v['cls']} {at}")
        return "\n".join(lines)
