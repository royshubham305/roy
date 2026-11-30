"""Roy pretty-printers for LLDB (stage 9, Phase B1).

Reads Roy values straight out of the debuggee's memory, using the
layouts in the stage-9 notes: RoyStr = 16-byte header (u64 len, u32
magic 0x524f5953 "ROYS", u32 pad) before the bytes; typed arrays =
i64 length at ptr[-1], elements at ptr[0..]; NV (dict/val) = struct
Roy { i32 kind @0; i64 i @8; double f @16; char *s @24; NV **items
@32; char **keys @40; char *tag @48; i64 n @56; i64 cap @64 }, kinds
0 nothing, 1 truth, 2 whole, 3 decimal, 4 text, 5 list, 6 record,
7 set, 8 tuple, 9 struct.

The DWARF side names each Roy type after a complete struct tag
(RoyStr, RoyIntArray, RoyFloatArray, RoyStrArray, RoyBoolArray,
RoyRecord, RoyVal, RoySet, RoyTuple, RoyStruct) emitted by
roy_llvm_gen.py:_ll_dbg_type; this script registers summaries and
synthetic children on those names. Loaded automatically by
`roy lldb prog.roy N --llvm` (debugger_cmd prepends
`command script import` for this file), or by hand in plain lldb
with `command script import <path>/roy/lldb_roy.py`.

Ported from the Phase A prototype (.tmp/phase9a/roy_lldb_proto.py),
with the dict type renamed RoyDict -> RoyRecord per the Phase A
design, and a validity guard on the FindFirstType lookups so a
child type that is somehow missing falls back to a void pointer
instead of failing the whole summary.
"""
import lldb
import struct

MAGIC = 0x524F5953


def _read(process, addr, size):
    err = lldb.SBError()
    data = process.ReadMemory(addr, size, err)
    if err.Fail() or data is None or len(data) < size:
        return None
    return data


def _u64(process, addr):
    b = _read(process, addr, 8)
    return struct.unpack("<Q", b)[0] if b else None


def _i64(process, addr):
    b = _read(process, addr, 8)
    return struct.unpack("<q", b)[0] if b else None


def _ptr(process, addr):
    return _u64(process, addr)


def _cstr(process, addr, limit=4096):
    if not addr:
        return ""
    b = _read(process, addr, limit)
    if b is None:
        return None
    return b.split(b"\x00", 1)[0].decode("utf-8", "replace")


def _str_text(valobj):
    """Text of a RoyStr* value, or None if the header magic is wrong."""
    addr = valobj.GetValueAsUnsigned()
    if not addr:
        return None
    process = valobj.GetProcess()
    head = _read(process, addr - 16, 16)
    if head is None:
        return None
    length, magic = struct.unpack("<QI", head[:12])
    if magic != MAGIC:
        return None
    if length > 1_000_000:
        return None
    raw = _read(process, addr, length)
    if raw is None:
        return None
    return raw.decode("utf-8", "replace")


def _named_ptr_type(valobj, name):
    """SBType for <name>*, falling back to void* when the DWARF type
    is not findable, so a summary never fails on the lookup."""
    target = valobj.GetTarget()
    t = target.FindFirstType(name)
    if t.IsValid():
        return t.GetPointerType()
    return target.GetBasicType(lldb.eBasicTypeVoid).GetPointerType()


def roy_str_summary(valobj, _dict):
    text = _str_text(valobj)
    if text is None:
        return "(not a Roy string)"
    return '"%s"' % text


def _nv_kind(valobj):
    addr = valobj.GetValueAsUnsigned()
    if not addr:
        return None, None
    process = valobj.GetProcess()
    b = _read(process, addr, 4)
    if b is None:
        return None, None
    return struct.unpack("<i", b)[0], process


KIND_NAMES = {0: "nothing", 1: "truth", 2: "whole", 3: "decimal",
              4: "text", 5: "list", 6: "record", 7: "set", 8: "tuple",
              9: "struct"}


def roy_val_summary(valobj, _dict):
    kind, process = _nv_kind(valobj)
    if kind is None:
        return "(unreadable Roy value)"
    addr = valobj.GetValueAsUnsigned()
    if kind == 0:
        return "nothing"
    if kind == 1:
        return "true" if (_i64(process, addr + 8) or 0) else "false"
    if kind == 2:
        return str(_i64(process, addr + 8))
    if kind == 3:
        b = _read(process, addr + 16, 8)
        return repr(struct.unpack("<d", b)[0]) if b else "?"
    if kind == 4:
        s = _ptr(process, addr + 24)
        if not s:
            return '""'
        head = _read(process, s - 16, 16)
        if head is None:
            return "(bad text)"
        length, magic = struct.unpack("<QI", head[:12])
        if magic != MAGIC:
            return "(bad text)"
        raw = _read(process, s, length)
        if raw is None:
            return "(bad text)"
        return '"%s"' % raw.decode("utf-8", "replace")
    if kind in (5, 6):
        n = _i64(process, addr + 56)
        return "%s (len %d)" % (KIND_NAMES[kind], n if n is not None else -1)
    if kind == 9:
        tag = _cstr(process, _ptr(process, addr + 48) or 0)
        return "struct %s" % (tag or "?")
    return KIND_NAMES.get(kind, "kind %d" % kind)


def _array_len(valobj):
    addr = valobj.GetValueAsUnsigned()
    if not addr:
        return 0
    n = _i64(valobj.GetProcess(), addr - 8)
    return n if n is not None and 0 <= n <= 100000 else 0


class _RoyArray:
    def __init__(self, valobj, _dict):
        self.valobj = valobj
        self.length = _array_len(valobj)

    def num_children(self):
        return self.length

    def get_child_index(self, name):
        try:
            i = int(name.lstrip("[").rstrip("]"))
        except ValueError:
            return -1
        return i if 0 <= i < self.length else -1

    def _elem_addr(self, index):
        return self.valobj.GetValueAsUnsigned() + 8 * index


class RoyIntArray(_RoyArray):
    def get_child_at_index(self, index):
        if index < 0 or index >= self.length:
            return None
        t = self.valobj.GetTarget().GetBasicType(lldb.eBasicTypeLong)
        return self.valobj.CreateValueFromAddress("[%d]" % index,
                                                  self._elem_addr(index), t)

    def get_summary(self):
        vals = []
        for i in range(min(self.length, 8)):
            v = _i64(self.valobj.GetProcess(), self._elem_addr(i))
            vals.append(str(v))
        s = ", ".join(vals)
        if self.length > 8:
            s += ", ..."
        return "[%s] (len %d)" % (s, self.length)


class RoyFloatArray(_RoyArray):
    def get_child_at_index(self, index):
        if index < 0 or index >= self.length:
            return None
        t = self.valobj.GetTarget().GetBasicType(lldb.eBasicTypeDouble)
        return self.valobj.CreateValueFromAddress("[%d]" % index,
                                                  self._elem_addr(index), t)

    def get_summary(self):
        vals = []
        for i in range(min(self.length, 8)):
            b = _read(self.valobj.GetProcess(), self._elem_addr(i), 8)
            vals.append(repr(struct.unpack("<d", b)[0]) if b else "?")
        s = ", ".join(vals)
        if self.length > 8:
            s += ", ..."
        return "[%s] (len %d)" % (s, self.length)


class RoyStrArray(_RoyArray):
    def get_child_at_index(self, index):
        if index < 0 or index >= self.length:
            return None
        t = _named_ptr_type(self.valobj, "RoyStr")
        return self.valobj.CreateValueFromAddress("[%d]" % index,
                                                  self._elem_addr(index), t)

    def get_summary(self):
        vals = []
        for i in range(min(self.length, 8)):
            child = self.get_child_at_index(i)
            text = _str_text(child) if child else None
            vals.append('"%s"' % text if text is not None else "?")
        s = ", ".join(vals)
        if self.length > 8:
            s += ", ..."
        return "[%s] (len %d)" % (s, self.length)


class RoyBoolArray(_RoyArray):
    def get_child_at_index(self, index):
        if index < 0 or index >= self.length:
            return None
        t = self.valobj.GetTarget().GetBasicType(lldb.eBasicTypeBool)
        return self.valobj.CreateValueFromAddress("[%d]" % index,
                                                  self._elem_addr(index), t)

    def get_summary(self):
        vals = []
        for i in range(min(self.length, 8)):
            v = _i64(self.valobj.GetProcess(), self._elem_addr(i))
            vals.append("true" if v else "false")
        s = ", ".join(vals)
        if self.length > 8:
            s += ", ..."
        return "[%s] (len %d)" % (s, self.length)


class _RoyNV:
    """Synthetic children for an NV*: list -> [i], record -> key names."""

    def __init__(self, valobj, _dict):
        self.valobj = valobj
        kind, _ = _nv_kind(valobj)
        self.kind = kind
        self.addr = valobj.GetValueAsUnsigned()
        self.process = valobj.GetProcess()
        self.n = 0
        self.keys = []
        if kind in (5, 6) and self.addr:
            n = _i64(self.process, self.addr + 56)
            self.n = n if n is not None and 0 <= n <= 100000 else 0
            if kind == 6:
                keys_addr = _ptr(self.process, self.addr + 40)
                for i in range(self.n):
                    kp = _ptr(self.process, keys_addr + 8 * i)
                    self.keys.append(_cstr(self.process, kp or 0) if kp else "?")

    def num_children(self):
        return self.n if self.kind in (5, 6) else 0

    def get_child_index(self, name):
        if self.kind == 5:
            try:
                i = int(name.lstrip("[").rstrip("]"))
            except ValueError:
                return -1
            return i if 0 <= i < self.n else -1
        if self.kind == 6:
            return self.keys.index(name) if name in self.keys else -1
        return -1

    def get_child_at_index(self, index):
        if index < 0 or index >= self.n:
            return None
        items = _ptr(self.process, self.addr + 32)
        t = _named_ptr_type(self.valobj, "RoyVal")
        name = "[%d]" % index if self.kind == 5 else self.keys[index]
        return self.valobj.CreateValueFromAddress(name, items + 8 * index, t)


class RoyRecord(_RoyNV):
    def get_summary(self):
        if self.kind != 6:
            return roy_val_summary(self.valobj, None)
        parts = []
        for i in range(min(self.n, 6)):
            child = self.get_child_at_index(i)
            parts.append('%s = %s' % (self.keys[i],
                                      roy_val_summary(child, None) if child else "?"))
        s = ", ".join(parts)
        if self.n > 6:
            s += ", ..."
        return "{%s}" % s


class RoyVal(_RoyNV):
    pass


def _array_summary_text(valobj, fmt):
    addr = valobj.GetValueAsUnsigned()
    n = _array_len(valobj)
    vals = []
    for i in range(min(n, 8)):
        vals.append(fmt(valobj, addr + 8 * i))
    s = ", ".join(vals)
    if n > 8:
        s += ", ..."
    return "[%s] (len %d)" % (s, n)


def _i64_str(_v, addr):
    v = _i64(_v.GetProcess(), addr)
    return str(v)


def _f64_str(_v, addr):
    b = _read(_v.GetProcess(), addr, 8)
    return repr(struct.unpack("<d", b)[0]) if b else "?"


def _str_elem_str(v, addr):
    p = _ptr(v.GetProcess(), addr)
    if not p:
        return '""'
    head = _read(v.GetProcess(), p - 16, 16)
    if head is None:
        return "?"
    length, magic = struct.unpack("<QI", head[:12])
    if magic != MAGIC:
        return "?"
    raw = _read(v.GetProcess(), p, length)
    return '"%s"' % raw.decode("utf-8", "replace") if raw is not None else "?"


def _bool_str(_v, addr):
    return "true" if _i64(_v.GetProcess(), addr) else "false"


def roy_int_array_summary(valobj, _dict):
    return _array_summary_text(valobj, _i64_str)


def roy_float_array_summary(valobj, _dict):
    return _array_summary_text(valobj, _f64_str)


def roy_str_array_summary(valobj, _dict):
    return _array_summary_text(valobj, _str_elem_str)


def roy_bool_array_summary(valobj, _dict):
    return _array_summary_text(valobj, _bool_str)


def roy_record_summary(valobj, _dict):
    prov = RoyRecord(valobj, None)
    if prov.kind != 6:
        return roy_val_summary(valobj, None)
    parts = []
    for i in range(min(prov.n, 6)):
        child = prov.get_child_at_index(i)
        parts.append('%s = %s' % (prov.keys[i],
                                  roy_val_summary(child, None) if child else "?"))
    s = ", ".join(parts)
    if prov.n > 6:
        s += ", ..."
    return "{%s}" % s


def __lldb_init_module(debugger, _dict):
    for cmd in (
        'type summary add -F lldb_roy.roy_str_summary -x "RoyStr \\*$"',
        'type summary add -F lldb_roy.roy_val_summary -x "RoyVal \\*$"',
        'type summary add -F lldb_roy.roy_val_summary -x "RoySet \\*$"',
        'type summary add -F lldb_roy.roy_val_summary -x "RoyTuple \\*$"',
        'type summary add -F lldb_roy.roy_val_summary -x "RoyStruct \\*$"',
        'type summary add -F lldb_roy.roy_record_summary -x "RoyRecord \\*$"',
        'type summary add -F lldb_roy.roy_int_array_summary -x "RoyIntArray \\*$"',
        'type summary add -F lldb_roy.roy_float_array_summary -x "RoyFloatArray \\*$"',
        'type summary add -F lldb_roy.roy_str_array_summary -x "RoyStrArray \\*$"',
        'type summary add -F lldb_roy.roy_bool_array_summary -x "RoyBoolArray \\*$"',
        'type synthetic add -l lldb_roy.RoyIntArray -x "RoyIntArray \\*$"',
        'type synthetic add -l lldb_roy.RoyFloatArray -x "RoyFloatArray \\*$"',
        'type synthetic add -l lldb_roy.RoyStrArray -x "RoyStrArray \\*$"',
        'type synthetic add -l lldb_roy.RoyBoolArray -x "RoyBoolArray \\*$"',
        'type synthetic add -l lldb_roy.RoyRecord -x "RoyRecord \\*$"',
        'type synthetic add -l lldb_roy.RoyVal -x "RoyVal \\*$"',
        'type synthetic add -l lldb_roy.RoyVal -x "RoySet \\*$"',
        'type synthetic add -l lldb_roy.RoyVal -x "RoyTuple \\*$"',
        'type synthetic add -l lldb_roy.RoyVal -x "RoyStruct \\*$"',
    ):
        debugger.HandleCommand(cmd)
    print("Roy pretty-printers loaded")
