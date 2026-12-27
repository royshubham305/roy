// Roy JavaScript runtime. Every Roy builtin the JS target knows is
// a function on the Roy object. Values map to plain JavaScript:
// int and float are number, str is string, bool is true/false,
// nothing is null, list is Array, dict is a plain object, set is a
// JS Set, tuple is an Array, struct is an object with a __tag__ key,
// val is any of these. A [int] array is a plain Array of numbers.

const Roy = (function () {
  const N = {};

  // -- values and printing ---------------------------------------------
  // Roy prints a bool as true/false, a nothing as "nothing", and joins
  // several values with a space, like print does. A list, set or tuple
  // prints as [a,b] with no spaces, nested values as JSON, and a record
  // as {"k":v}. This matches the C rendering exactly.
  function render(v, asJson) {
    if (v === null || v === undefined) return asJson ? "null" : "nothing";
    if (v === true) return "true";
    if (v === false) return "false";
    if (typeof v === "number") {
      if (asJson) return JSON.stringify(v);
      return String(v);
    }
    if (typeof v === "string") return asJson ? JSON.stringify(v) : v;
    if (Array.isArray(v)) {
      return "[" + v.map((x) => render(x, true)).join(",") + "]";
    }
    if (v instanceof Set) {
      return "[" + [...v].map((x) => render(x, true)).join(",") + "]";
    }
    if (typeof v === "object") {
      const tag = v.__tag__;
      const keys = Object.keys(v).filter((k) => k !== "__tag__");
      const inner = keys.map((k) => JSON.stringify(k) + ":" + render(v[k], true)).join(",");
      if (!asJson && tag) return tag + "{" + inner + "}";
      return "{" + inner + "}";
    }
    return String(v);
  }
  function text(v) { return render(v, false); }
  N.text = text;
  N.render = render;

  // describe() reads a value back in plain words, like the C version.
  function describe(v) {
    if (v === null || v === undefined) return "nothing";
    if (v === true) return "true";
    if (v === false) return "false";
    if (typeof v === "number") return "the number " + String(v);
    if (typeof v === "string") return 'the text "' + v + '"';
    if (Array.isArray(v)) {
      const show = v.slice(0, 3).map(describe);
      let s = "a list with " + v.length + (v.length === 1 ? " item" : " items");
      if (v.length) s += ": " + show.join(", ");
      if (v.length > 3) s += ", and more";
      return s;
    }
    if (v instanceof Set) {
      const arr = [...v];
      const show = arr.slice(0, 3).map(describe);
      let s = "a set with " + arr.length + (arr.length === 1 ? " member" : " members");
      if (arr.length) s += ": " + show.join(", ");
      if (arr.length > 3) s += ", and more";
      return s;
    }
    if (typeof v === "object") {
      const tag = v.__tag__;
      const keys = Object.keys(v).filter((k) => k !== "__tag__");
      const show = keys.slice(0, 3);
      let s;
      if (tag) s = "a " + tag + " with " + keys.length + (keys.length === 1 ? " field" : " fields");
      else s = "a record with " + keys.length + (keys.length === 1 ? " key" : " keys");
      if (keys.length) s += ": " + show.join(", ");
      if (keys.length > 3) s += ", and more";
      return s;
    }
    return "nothing";
  }
  N.describe = describe;

  function print(...args) {
    console.log(args.map(text).join(" "));
  }
  N.print = print;
  N.say = print;

  // -- type helpers -----------------------------------------------------
  // A tuple is a list with a non-enumerable __tuple mark, so it stays
  // a plain Array for JSON and printing but kind_of can tell it apart.
  function markTuple(arr) {
    Object.defineProperty(arr, "__tuple", { value: true, enumerable: false });
    return arr;
  }
  N.is_tuple = function (v) {
    return Array.isArray(v) && v.__tuple === true;
  };
  N.kind_of = function (v) {
    if (v === null || v === undefined) return "null";
    if (typeof v === "boolean") return "bool";
    if (typeof v === "number") return Number.isInteger(v) ? "int" : "float";
    if (typeof v === "string") return "str";
    if (Array.isArray(v)) return N.is_tuple(v) ? "tuple" : "list";
    if (v instanceof Set) return "set";
    if (typeof v === "object") return v.__tag__ ? "struct" : "dict";
    return "val";
  };
  N.to_int = function (v) {
    if (typeof v === "number") return Math.trunc(v);
    if (typeof v === "boolean") return v ? 1 : 0;
    if (typeof v === "string") {
      const t = v.trim();
      if (!/^[+-]?\d+$/.test(t)) N._fail("that text is not a whole number, so to_int() cannot use it\n  fix: check the text first with is_number(text), and use your own spare value when it is not a number");
      return parseInt(t, 10);
    }
    throw new Error("cannot make a whole number from " + text(v));
  };
  N.to_float = function (v) {
    if (typeof v === "number") return v;
    if (typeof v === "boolean") return v ? 1 : 0;
    if (typeof v === "string") {
      const t = v.trim();
      if (t === "" || isNaN(Number(t))) N._fail("that text is not a number, so to_float() cannot use it\n  fix: check the text first with is_number(text), and use your own spare value when it is not a number");
      return Number(t);
    }
    throw new Error("cannot make a decimal from " + text(v));
  };
  N.to_text = function (v) { return text(v); };
  N.as_int = function (v) { return N.to_int(v); };
  N.as_float = function (v) { return N.to_float(v); };
  N.as_text = function (v) { return text(v); };
  N.as_bool = function (v) {
    if (typeof v === "boolean") return v;
    if (typeof v === "number") return v !== 0;
    if (typeof v === "string") return v.length > 0;
    if (v === null || v === undefined) return false;
    return true;
  };
  N.is_number = function (s) {
    if (typeof s === "number") return true;
    if (typeof s !== "string") return false;
    return s.trim() !== "" && !isNaN(Number(s));
  };
  N.parse_int = function (s) { return N.to_int(s); };
  N.parse_float = function (s) { return N.to_float(s); };
  N.same = function (a, b) {
    if (Array.isArray(a) && Array.isArray(b)) {
      if (a.length !== b.length) return false;
      for (let i = 0; i < a.length; i++) if (!N.same(a[i], b[i])) return false;
      return true;
    }
    if (a instanceof Set && b instanceof Set) {
      if (a.size !== b.size) return false;
      for (const x of a) if (!b.has(x)) return false;
      return true;
    }
    return a === b;
  };

  // -- containers -------------------------------------------------------
  N.list = function () { return []; };
  N.dict = function () { return {}; };
  N.ints = function (n) { return new Array(n).fill(0); };
  N.floats = function (n) { return new Array(n).fill(0.0); };
  N.strs = function (n) { return new Array(n).fill(""); };
  N.bools = function (n) { return new Array(n).fill(false); };
  N.set = function () { return new Set(); };
  N.len = function (v) {
    if (typeof v === "string") return v.length;
    if (Array.isArray(v)) return v.length;
    if (v instanceof Set) return v.size;
    if (typeof v === "object" && v !== null) {
      return Object.keys(v).filter((k) => k !== "__tag__").length;
    }
    throw new Error("len() needs text, a list, a set or a record");
  };
  // Look a value up by index or by key, and fail with a plain sentence
  // when it is not there, like the C version does. A plain obj[i] in
  // JavaScript would quietly give back undefined instead.
  N.at = function (v, i) {
    if (v === null || v === undefined) {
      throw new Error("cannot take an item from a name that holds nothing yet");
    }
    if (typeof v === "string") {
      if (typeof i !== "number" || i < 0 || i >= v.length) {
        throw new Error("that index is out of range");
      }
      return v[i];
    }
    if (Array.isArray(v)) {
      if (typeof i !== "number" || i < 0 || i >= v.length) {
        throw new Error("that index is out of range");
      }
      return v[i];
    }
    if (v instanceof Set) throw new Error("a set cannot be looked up by index");
    if (typeof v === "object") {
      if (!Object.prototype.hasOwnProperty.call(v, i)) {
        throw new Error('nothing is stored under "' + i + '"');
      }
      return v[i];
    }
    throw new Error("only a list, a tuple or a record can be looked up");
  };
  // Division and modulo fail on a zero divisor, like the C version.
  // JavaScript would quietly give back Infinity or NaN instead.
  N.div = function (a, b) {
    if (b === 0) throw new Error("division by zero\n  fix: check that the number you divide by is not 0 first");
    return a / b;
  };
  N.mod = function (a, b) {
    if (b === 0) throw new Error("division by zero\n  fix: check that the number you divide by is not 0 first");
    return a % b;
  };
  N.idiv = function (a, b) {
    if (b === 0) throw new Error("division by zero\n  fix: check that the number you divide by is not 0 first");
    return Math.floor(a / b);
  };
  // Set a list item or a record key, and fail with a plain sentence
  // when the index is out of range, like the C version does.
  N.set_at = function (v, i, val) {
    if (Array.isArray(v)) {
      if (typeof i !== "number" || i < 0 || i >= v.length) {
        throw new Error("that index is out of range");
      }
      v[i] = val;
      return 1;
    }
    if (typeof v === "object" && v !== null) {
      v[i] = val;
      return 1;
    }
    throw new Error("only a list or a record can be written to");
  };
  N.push = function (xs, v) { xs.push(v); return 1; };
  N.pop = function (xs) {
    if (xs.length === 0) throw new Error("that list is empty");
    return xs.pop();
  };
  N.insert = function (xs, i, v) { xs.splice(i, 0, v); return 1; };
  N.remove = function (xs, i) {
    if (i < 0 || i >= xs.length) throw new Error("that index is out of range");
    return xs.splice(i, 1)[0];
  };
  N.clear = function (xs) { xs.length = 0; return 1; };
  N.slice = function (xs, lo, hi) { return xs.slice(lo, hi); };
  N.concat = function (a, b) { return a.concat(b); };
  N.index_of = function (xs, v) {
    if (typeof xs === "string") return xs.indexOf(v);
    if (xs instanceof Set) {
      let i = 0;
      for (const x of xs) {
        if (N.same(x, v)) return i;
        i += 1;
      }
      return -1;
    }
    for (let i = 0; i < xs.length; i++) if (N.same(xs[i], v)) return i;
    return -1;
  };
  N.contains_item = function (xs, v) {
    if (xs instanceof Set) return xs.has(v);
    return N.index_of(xs, v) >= 0;
  };
  N.has = function (d, k) { return Object.prototype.hasOwnProperty.call(d, k); };
  N.reverse = function (xs) { xs.reverse(); return 1; };
  N.min = function (a, b) { return a < b ? a : b; };
  N.max = function (a, b) { return a > b ? a : b; };
  N.min_of = function (xs) {
    if (xs.length === 0) throw new Error("min_of() needs at least one value");
    return xs.reduce((a, b) => (a < b ? a : b));
  };
  N.max_of = function (xs) {
    if (xs.length === 0) throw new Error("max_of() needs at least one value");
    return xs.reduce((a, b) => (a > b ? a : b));
  };
  N.sum = function (xs) { return xs.reduce((a, b) => a + b, 0); };
  N.sort = function (xs) { xs.sort((a, b) => (a < b ? -1 : a > b ? 1 : 0)); return 1; };
  // A record's own keys, never the struct tag.
  function recKeys(d) {
    return Object.keys(d).filter((k) => k !== "__tag__");
  }
  N.values = function (d) { return recKeys(d).map((k) => d[k]); };
  N.keys = function (d) { return recKeys(d); };
  N.key_at = function (d, i) { return recKeys(d)[i]; };
  N.items = function (d) {
    return recKeys(d).map((k) => [k, d[k]]);
  };
  N.merge = function (a, b) { return Object.assign({}, a, b); };
  N.from_pairs = function (pairs) {
    const d = {};
    for (const [k, v] of pairs) d[k] = v;
    return d;
  };
  N.to_pairs = function (d) { return recKeys(d).map((k) => [k, d[k]]); };
  N.get = function (d, k, spare) {
    if (Object.prototype.hasOwnProperty.call(d, k)) return d[k];
    if (spare !== undefined) return spare;
    throw new Error("nothing is stored under " + JSON.stringify(k));
  };
  N.del_key = function (d, k) { delete d[k]; return 1; };
  N.add = function (s, v) { s.add(v); return 1; };
  N.discard = function (s, v) { s.delete(v); return 1; };
  N.union = function (a, b) { return new Set([...a, ...b]); };
  N.intersect = function (a, b) { return new Set([...a].filter((x) => b.has(x))); };
  N.diff = function (a, b) { return new Set([...a].filter((x) => !b.has(x))); };
  N.split = function (s, sep) { return s.split(sep); };
  N.join = function (xs, sep) { return xs.map(text).join(sep); };
  N.box = function (v) { return v; };
  N.pair = function (a, b) { return markTuple([a, b]); };
  N.triple = function (a, b, c) { return markTuple([a, b, c]); };
  N.to_tuple = function (xs) { return markTuple([...xs]); };
  N.first = function (t) { return t[0]; };
  // second is overloaded in Roy: a tuple or list gives back its second
  // item, a timestamp gives back its seconds component.
  N.second = function (t) {
    if (typeof t === "number") return new Date(t * 1000).getSeconds();
    return t[1];
  };
  N.third = function (t) { return t[2]; };
  N.struct = function (name, pairs) {
    const d = { __tag__: name };
    for (const [k, v] of pairs) d[k] = v;
    return d;
  };
  N.as_struct = function (d, name) {
    const out = Object.assign({}, d);
    out.__tag__ = name;
    return out;
  };
  N.struct_name = function (s) { return s.__tag__ || ""; };
  N.to_dict = function (s) {
    const out = Object.assign({}, s);
    delete out.__tag__;
    return out;
  };
  N.to_list = function (v) {
    if (Array.isArray(v)) return [...v];
    if (v instanceof Set) return [...v];
    if (typeof v === "object" && v !== null) {
      return Object.keys(v).filter((k) => k !== "__tag__").map((k) => v[k]);
    }
    return [v];
  };

  // -- callbacks over lists and arrays ----------------------------------
  N.map = function (xs, f) { return xs.map((x) => f(x)); };
  N.filter = function (xs, f) { return xs.filter((x) => f(x)); };
  N.reduce = function (xs, f, init) { return xs.reduce((a, x) => f(a, x), init); };
  N.any = function (xs, f) { return xs.some((x) => f(x)); };
  N.all = function (xs, f) { return xs.every((x) => f(x)); };
  N.sort_by = function (xs, f) {
    xs.sort((a, b) => {
      const ka = f(a), kb = f(b);
      return ka < kb ? -1 : ka > kb ? 1 : 0;
    });
    return 1;
  };
  N.group_by = function (xs, f) {
    const d = {};
    for (const x of xs) {
      const k = text(f(x));
      if (!d[k]) d[k] = [];
      d[k].push(x);
    }
    return d;
  };
  N.zip = function (a, b) {
    const out = [];
    const n = Math.min(a.length, b.length);
    for (let i = 0; i < n; i++) out.push([a[i], b[i]]);
    return out;
  };
  N.enumerate = function (xs) { return xs.map((x, i) => [i, x]); };

  // -- strings ----------------------------------------------------------
  N.upper = function (s) { return s.toUpperCase(); };
  N.lower = function (s) { return s.toLowerCase(); };
  N.trim = function (s) { return s.trim(); };
  N.strip = function (s) { return s.trim(); };
  N.starts_with = function (s, pre) { return s.startsWith(pre); };
  N.ends_with = function (s, suf) { return s.endsWith(suf); };
  N.contains = function (xs, v) { return N.contains_item(xs, v); };
  N.trim_start = function (s) { return s.trimStart(); };
  N.trim_end = function (s) { return s.trimEnd(); };
  N.replace = function (s, a, b) { return s.split(a).join(b); };
  N.replace_all = function (s, a, b) { return s.split(a).join(b); };
  N.find = function (s, x) { return s.indexOf(x); };
  N.last_index_of = function (s, x) { return s.lastIndexOf(x); };
  N.substr = function (s, start, len) { return s.substr(start, len); };
  N.char_at = function (s, i) { return s[i] || ""; };
  N.lines = function (s) { return s.split("\n"); };
  N.chars = function (s) { return [...s]; };
  N.pad_left = function (s, n, ch) { return s.padStart(n, ch || " "); };
  N.pad_right = function (s, n, ch) { return s.padEnd(n, ch || " "); };
  N.count_sub = function (s, sub) {
    if (sub === "") return 0;
    return s.split(sub).length - 1;
  };
  N.is_digit = function (s) { return /^[0-9]$/.test(s); };
  N.is_alpha = function (s) { return /^[A-Za-z]$/.test(s); };
  N.is_space = function (s) { return /^\s$/.test(s); };
  N.to_upper_first = function (s) {
    return s.length ? s[0].toUpperCase() + s.slice(1) : s;
  };

  // -- maths ------------------------------------------------------------
  N.abs = function (x) { return Math.abs(x); };
  N.sqrt = function (x) { return Math.sqrt(x); };
  N.floor = function (x) { return Math.floor(x); };
  N.ceil = function (x) { return Math.ceil(x); };
  N.round = function (x) { return Math.round(x); };
  N.trunc = function (x) { return Math.trunc(x); };
  N.pow = function (a, b) { return Math.pow(a, b); };
  N.sin = function (x) { return Math.sin(x); };
  N.cos = function (x) { return Math.cos(x); };
  N.tan = function (x) { return Math.tan(x); };
  N.asin = function (x) { return Math.asin(x); };
  N.acos = function (x) { return Math.acos(x); };
  N.atan = function (x) { return Math.atan(x); };
  N.atan2 = function (y, x) { return Math.atan2(y, x); };
  N.sinh = function (x) { return Math.sinh(x); };
  N.cosh = function (x) { return Math.cosh(x); };
  N.tanh = function (x) { return Math.tanh(x); };
  N.log = function (x) { return Math.log(x); };
  N.log2 = function (x) { return Math.log2(x); };
  N.exp = function (x) { return Math.exp(x); };
  N.cbrt = function (x) { return Math.cbrt(x); };
  N.hypot = function (a, b) { return Math.hypot(a, b); };
  N.is_nan = function (x) { return Number.isNaN(x); };
  N.is_inf = function (x) { return !Number.isFinite(x) && !Number.isNaN(x); };
  N.gcd = function (a, b) {
    a = Math.abs(a); b = Math.abs(b);
    while (b) { const t = b; b = a % b; a = t; }
    return a;
  };
  N.lcm = function (a, b) { return Math.abs(a * b) / N.gcd(a, b); };
  N.clamp = function (x, lo, hi) { return Math.min(hi, Math.max(lo, x)); };
  N.pi = function () { return Math.PI; };
  N.e = function () { return Math.E; };

  // -- JSON -------------------------------------------------------------
  N.json_parse = function (s) {
    try { return JSON.parse(s); }
    catch (e) { throw new Error("that JSON is not valid: " + e.message); }
  };
  N.json_text = function (v) { return JSON.stringify(v); };
  N.json_ok = function (s) {
    try { JSON.parse(s); return true; } catch (e) { return false; }
  };
  N.json_pretty = function (v) { return JSON.stringify(v, null, 2); };

  // -- format -----------------------------------------------------------
  // Money and rupees use the rupee or dollar sign, Indian or western
  // grouping, and two decimals by default, like the C version.
  // Percent uses no decimals by default. "N decimals" sets the count.
  function groupDigits(intPart, indian) {
    if (!indian) return intPart.replace(/\B(?=(\d{3})+(?!\d))/g, ",");
    const last3 = intPart.slice(-3);
    let rest = intPart.slice(0, -3);
    if (rest) rest = rest.replace(/\B(?=(\d{2})+(?!\d))/g, ",") + ",";
    return rest + last3;
  }
  N.format = function (v, pat) {
    const num = Number(v);
    let dec = -1;
    const dotAt = pat.indexOf(".");
    if (dotAt >= 0) {
      dec = parseInt(pat.slice(dotAt + 1), 10);
      if (isNaN(dec) || dec > 10) dec = 10;
    }
    if (pat.indexOf("percent") >= 0) {
      if (dec < 0) dec = 0;
      return (num * 100).toFixed(dec) + "%";
    }
    if (pat.indexOf("money") >= 0 || pat.indexOf("rupees") >= 0) {
      const indian = pat.indexOf("rupees") >= 0;
      const sym = indian ? "\u20b9" : "$";
      if (dec < 0) dec = 2;
      const fixed = Math.abs(num).toFixed(dec);
      const parts = fixed.split(".");
      const sign = num < 0 ? "-" : "";
      let out = sign + sym + groupDigits(parts[0], indian);
      if (dec > 0) out += "." + parts[1];
      return out;
    }
    if (pat.indexOf("commas") >= 0) {
      const parts = String(v).split(".");
      const sign = parts[0].startsWith("-") ? "-" : "";
      const intPart = parts[0].replace("-", "");
      let out = sign + groupDigits(intPart, false);
      if (parts[1] !== undefined) out += "." + parts[1];
      return out;
    }
    if (pat === "date") return new Date(num * 1000).toISOString().slice(0, 10);
    if (pat === "time") return new Date(num * 1000).toISOString().slice(11, 19);
    if (pat === "datetime") return new Date(num * 1000).toISOString().replace("T", " ").slice(0, 19);
    const m = pat.match(/^(\d+) decimals$/);
    if (m) return num.toFixed(parseInt(m[1], 10));
    if (dec >= 0) return num.toFixed(dec);
    return String(v);
  };
  N.format_indian = function (v) {
    return groupDigits(String(v).split(".")[0], true);
  };

  // -- errors, attempts and checks --------------------------------------
  N.fail = function (msg) { throw new Error(msg); };
  N._attempt_depth = 0;
  N.attempt = function (f) {
    N._attempt_depth++;
    try { return { ok: true, value: f(), error: "" }; }
    catch (e) { return { ok: false, value: null, error: e.message }; }
    finally { N._attempt_depth--; }
  };
  // A broken promise stops the program with the plain sentence, the
  // same words the C version prints, never a Node stack trace. Inside
  // attempt() it throws instead, so attempt can catch it like C does.
  N._fail = function (msg) {
    if (N._attempt_depth > 0) throw new Error(msg);
    if (typeof process !== "undefined" && process.exit) {
      console.error("roy: runtime error: " + msg);
      process.exit(1);
    }
    throw new Error(msg);
  };
  N.promise = function (ok, msg) {
    if (ok) return 1;
    if (N._attempt_depth > 0) throw new Error(msg);
    if (typeof process !== "undefined" && process.exit) {
      console.error("roy: runtime error: " + msg);
      process.exit(1);
    }
    throw new Error(msg);
  };
  N.check = function (cond, label) {
    if (!cond) {
      console.error("FAIL: " + label);
      N._failures = (N._failures || 0) + 1;
    } else {
      N._checks = (N._checks || 0) + 1;
    }
    return 1;
  };
  N.assert_eq = function (a, b) { return N.check(N.same(a, b), "assert_eq"); };
  N.assert_true = function (c) { return N.check(!!c, "assert_true"); };
  N.assert_throws = function (f) {
    try { f(); return N.check(false, "assert_throws"); }
    catch (e) { return N.check(true, "assert_throws"); }
  };
  N.test_summary = function () {
    return (N._checks || 0) + " passed, " + (N._failures || 0) + " failed";
  };

  // -- time and arguments ------------------------------------------------
  N.now = function () { return Date.now() / 1000; };
  N.monotonic = function () {
    if (typeof performance !== "undefined") return performance.now() / 1000;
    return Date.now() / 1000;
  };
  N.date_today = function () { return new Date().toISOString().slice(0, 10); };
  N.iso = function (ts) { return new Date(Number(ts) * 1000).toISOString(); };
  N.year = function (ts) { return new Date(Number(ts) * 1000).getFullYear(); };
  N.month = function (ts) { return new Date(Number(ts) * 1000).getMonth() + 1; };
  N.day = function (ts) { return new Date(Number(ts) * 1000).getDate(); };
  N.hour = function (ts) { return new Date(Number(ts) * 1000).getHours(); };
  N.minute = function (ts) { return new Date(Number(ts) * 1000).getMinutes(); };
  N.weekday = function (ts) { return new Date(Number(ts) * 1000).getDay(); };
  N.time_parts = function (ts) {
    const d = new Date(Number(ts) * 1000);
    return { year: d.getFullYear(), month: d.getMonth() + 1, day: d.getDate(),
             hour: d.getHours(), minute: d.getMinutes(), second: d.getSeconds() };
  };
  N.add_seconds = function (ts, n) { return Number(ts) + Number(n); };
  N.diff_seconds = function (a, b) { return Number(a) - Number(b); };
  N.arg_count = function () { return (N._args || []).length; };
  N.arg = function (i) { return (N._args || [])[i] || ""; };
  N.args = function () { return [...(N._args || [])]; };

  // -- arenas ------------------------------------------------------------
  // JavaScript frees memory on its own, so an arena is a no-op that
  // gives back 1, like opening and closing one in the C version.
  N.arena_begin = function () { return 1; };
  N.arena_end = function () { return 1; };

  // -- dates -------------------------------------------------------------
  N.from_iso = function (s) { return new Date(s).getTime() / 1000; };
  N.parse_time = function (s, fmt) { return new Date(s).getTime() / 1000; };
  N.format_time = function (ts, fmt) {
    const d = new Date(Number(ts) * 1000);
    const pad = (n) => String(n).padStart(2, "0");
    if (fmt === "date") return d.getFullYear() + "-" + pad(d.getMonth() + 1) + "-" + pad(d.getDate());
    if (fmt === "time") return pad(d.getHours()) + ":" + pad(d.getMinutes()) + ":" + pad(d.getSeconds());
    if (fmt === "datetime") return d.getFullYear() + "-" + pad(d.getMonth() + 1) + "-" + pad(d.getDate()) + " " + pad(d.getHours()) + ":" + pad(d.getMinutes()) + ":" + pad(d.getSeconds());
    return d.toISOString();
  };
  N._rand_state = 0x9e3779b97f4a7c15n;
  N.seed = function (n) { N._rand_state = BigInt(n) || 1n; return 1; };
  N._next_rand = function () {
    let x = N._rand_state;
    x ^= x << 13n; x ^= x >> 7n; x ^= x << 17n;
    N._rand_state = x & 0xffffffffffffffffn;
    return Number(N._rand_state & 0xffffffffn) / 4294967296;
  };
  N.rand_float = function () { return N._next_rand(); };
  N.rand_int = function (lo, hi) {
    return lo + Math.floor(N._next_rand() * (hi - lo + 1));
  };
  N.rand_bool = function () { return N._next_rand() < 0.5; };
  N.choice = function (xs) { return xs[Math.floor(N._next_rand() * xs.length)]; };
  N.shuffle = function (xs) {
    for (let i = xs.length - 1; i > 0; i--) {
      const j = Math.floor(N._next_rand() * (i + 1));
      [xs[i], xs[j]] = [xs[j], xs[i]];
    }
    return 1;
  };
  N.sample = function (xs, n) {
    const copy = [...xs];
    N.shuffle(copy);
    return copy.slice(0, n);
  };
  N.uuid = function () {
    return "xxxxxxxx-xxxx-4xxx-yxxx-xxxxxxxxxxxx".replace(/[xy]/g, (c) => {
      const r = Math.floor(N._next_rand() * 16);
      const v = c === "x" ? r : (r & 0x3) | 0x8;
      return v.toString(16);
    });
  };

  // -- digests and password hashing --------------------------------------
  // SHA-256, HMAC-SHA256 and PBKDF2-HMAC-SHA256 in plain JavaScript, so
  // they work in Node and in a browser with no extra library. The
  // answers match the C version exactly, including the stored form
  // pbkdf2-sha256$100000$<salt>$<key>.
  const SHA_K = [0x428a2f98, 0x71374491, 0xb5c0fbcf, 0xe9b5dba5, 0x3956c25b, 0x59f111f1, 0x923f82a4, 0xab1c5ed5, 0xd807aa98, 0x12835b01, 0x243185be, 0x550c7dc3, 0x72be5d74, 0x80deb1fe, 0x9bdc06a7, 0xc19bf174, 0xe49b69c1, 0xefbe4786, 0x0fc19dc6, 0x240ca1cc, 0x2de92c6f, 0x4a7484aa, 0x5cb0a9dc, 0x76f988da, 0x983e5152, 0xa831c66d, 0xb00327c8, 0xbf597fc7, 0xc6e00bf3, 0xd5a79147, 0x06ca6351, 0x14292967, 0x27b70a85, 0x2e1b2138, 0x4d2c6dfc, 0x53380d13, 0x650a7354, 0x766a0abb, 0x81c2c92e, 0x92722c85, 0xa2bfe8a1, 0xa81a664b, 0xc24b8b70, 0xc76c51a3, 0xd192e819, 0xd6990624, 0xf40e3585, 0x106aa070, 0x19a4c116, 0x1e376c08, 0x2748774c, 0x34b0bcb5, 0x391c0cb3, 0x4ed8aa4a, 0x5b9cca4f, 0x682e6ff3, 0x748f82ee, 0x78a5636f, 0x84c87814, 0x8cc70208, 0x90befffa, 0xa4506ceb, 0xbef9a3f7, 0xc67178f2];
  function rotr32(x, n) { return (x >>> n) | (x << (32 - n)); }
  function toBytes(s) {
    if (typeof TextEncoder !== "undefined") return new TextEncoder().encode(s);
    const utf8 = unescape(encodeURIComponent(s));
    const out = new Uint8Array(utf8.length);
    for (let i = 0; i < utf8.length; i++) out[i] = utf8.charCodeAt(i);
    return out;
  }
  function sha256Bytes(data) {
    const h = [0x6a09e667, 0xbb67ae85, 0x3c6ef372, 0xa54ff53a, 0x510e527f, 0x9b05688c, 0x1f83d9ab, 0x5be0cd19];
    const l = data.length;
    const bitHi = Math.floor(l / 0x20000000);
    const bitLo = (l << 3) >>> 0;
    const total = (((l + 9 + 63) >> 6) << 6);
    const msg = new Uint8Array(total);
    msg.set(data);
    msg[l] = 0x80;
    msg[total - 8] = (bitHi >>> 24) & 0xff;
    msg[total - 7] = (bitHi >>> 16) & 0xff;
    msg[total - 6] = (bitHi >>> 8) & 0xff;
    msg[total - 5] = bitHi & 0xff;
    msg[total - 4] = (bitLo >>> 24) & 0xff;
    msg[total - 3] = (bitLo >>> 16) & 0xff;
    msg[total - 2] = (bitLo >>> 8) & 0xff;
    msg[total - 1] = bitLo & 0xff;
    const w = new Array(64);
    for (let off = 0; off < total; off += 64) {
      for (let i = 0; i < 16; i++) {
        w[i] = ((msg[off + i * 4] << 24) | (msg[off + i * 4 + 1] << 16) | (msg[off + i * 4 + 2] << 8) | msg[off + i * 4 + 3]) >>> 0;
      }
      for (let i = 16; i < 64; i++) {
        const s0 = (rotr32(w[i - 15], 7) ^ rotr32(w[i - 15], 18) ^ (w[i - 15] >>> 3)) >>> 0;
        const s1 = (rotr32(w[i - 2], 17) ^ rotr32(w[i - 2], 19) ^ (w[i - 2] >>> 10)) >>> 0;
        w[i] = (w[i - 16] + s0 + w[i - 7] + s1) >>> 0;
      }
      let a = h[0], b = h[1], c = h[2], d = h[3], e = h[4], f = h[5], g = h[6], hh = h[7];
      for (let i = 0; i < 64; i++) {
        const S1 = (rotr32(e, 6) ^ rotr32(e, 11) ^ rotr32(e, 25)) >>> 0;
        const ch = ((e & f) ^ (~e & g)) >>> 0;
        const t1 = (hh + S1 + ch + SHA_K[i] + w[i]) >>> 0;
        const S0 = (rotr32(a, 2) ^ rotr32(a, 13) ^ rotr32(a, 22)) >>> 0;
        const mj = ((a & b) ^ (a & c) ^ (b & c)) >>> 0;
        const t2 = (S0 + mj) >>> 0;
        hh = g; g = f; f = e; e = (d + t1) >>> 0; d = c; c = b; b = a; a = (t1 + t2) >>> 0;
      }
      h[0] = (h[0] + a) >>> 0; h[1] = (h[1] + b) >>> 0;
      h[2] = (h[2] + c) >>> 0; h[3] = (h[3] + d) >>> 0;
      h[4] = (h[4] + e) >>> 0; h[5] = (h[5] + f) >>> 0;
      h[6] = (h[6] + g) >>> 0; h[7] = (h[7] + hh) >>> 0;
    }
    const out = new Uint8Array(32);
    for (let i = 0; i < 8; i++) {
      out[i * 4] = (h[i] >>> 24) & 0xff;
      out[i * 4 + 1] = (h[i] >>> 16) & 0xff;
      out[i * 4 + 2] = (h[i] >>> 8) & 0xff;
      out[i * 4 + 3] = h[i] & 0xff;
    }
    return out;
  }
  function hexEncode(bytes) {
    let s = "";
    for (const b of bytes) s += b.toString(16).padStart(2, "0");
    return s;
  }
  function hexDecode(hex) {
    const out = new Uint8Array(hex.length / 2);
    for (let i = 0; i < out.length; i++) out[i] = parseInt(hex.slice(i * 2, i * 2 + 2), 16);
    return out;
  }
  function hmacSha256Bytes(keyBytes, msgBytes) {
    let k = keyBytes;
    if (k.length > 64) k = sha256Bytes(k);
    const k64 = new Uint8Array(64);
    k64.set(k.subarray(0, 64));
    const inner = new Uint8Array(64 + msgBytes.length);
    const outer = new Uint8Array(64 + 32);
    for (let i = 0; i < 64; i++) { inner[i] = k64[i] ^ 0x36; outer[i] = k64[i] ^ 0x5c; }
    inner.set(msgBytes, 64);
    const innerDigest = sha256Bytes(inner);
    outer.set(innerDigest, 64);
    return sha256Bytes(outer);
  }
  function pbkdf2Sha256(pwBytes, saltBytes, iters) {
    const msg = new Uint8Array(saltBytes.length + 4);
    msg.set(saltBytes);
    msg[saltBytes.length + 3] = 1;
    let u = hmacSha256Bytes(pwBytes, msg);
    const t = new Uint8Array(u);
    for (let j = 1; j < iters; j++) {
      u = hmacSha256Bytes(pwBytes, u);
      for (let i = 0; i < 32; i++) t[i] ^= u[i];
    }
    return t;
  }
  function randomSalt() {
    const salt = new Uint8Array(16);
    if (typeof crypto !== "undefined" && crypto.getRandomValues) {
      crypto.getRandomValues(salt);
    } else {
      for (let i = 0; i < 16; i++) salt[i] = Math.floor(N._next_rand() * 256);
    }
    return salt;
  }
  N.sha256 = function (s) { return hexEncode(sha256Bytes(toBytes(s))); };

  // -- SHA-512 and Ed25519 -------------------------------------------------
  // SHA-512 (FIPS 180-4) with BigInt, so the 64 bit words stay exact in
  // Node and in a browser, and Ed25519 on the same arithmetic. The
  // answers match the C version exactly. All values cross as lower case
  // hex text, never as raw bytes. A malformed input gives back "" for a
  // text result and false for verify, never a panic.

  const ED_K512 = [0x428a2f98d728ae22n, 0x7137449123ef65cdn, 0xb5c0fbcfec4d3b2fn, 0xe9b5dba58189dbbcn, 0x3956c25bf348b538n, 0x59f111f1b605d019n, 0x923f82a4af194f9bn, 0xab1c5ed5da6d8118n, 0xd807aa98a3030242n, 0x12835b0145706fben, 0x243185be4ee4b28cn, 0x550c7dc3d5ffb4e2n, 0x72be5d74f27b896fn, 0x80deb1fe3b1696b1n, 0x9bdc06a725c71235n, 0xc19bf174cf692694n, 0xe49b69c19ef14ad2n, 0xefbe4786384f25e3n, 0x0fc19dc68b8cd5b5n, 0x240ca1cc77ac9c65n, 0x2de92c6f592b0275n, 0x4a7484aa6ea6e483n, 0x5cb0a9dcbd41fbd4n, 0x76f988da831153b5n, 0x983e5152ee66dfabn, 0xa831c66d2db43210n, 0xb00327c898fb213fn, 0xbf597fc7beef0ee4n, 0xc6e00bf33da88fc2n, 0xd5a79147930aa725n, 0x06ca6351e003826fn, 0x142929670a0e6e70n, 0x27b70a8546d22ffcn, 0x2e1b21385c26c926n, 0x4d2c6dfc5ac42aedn, 0x53380d139d95b3dfn, 0x650a73548baf63den, 0x766a0abb3c77b2a8n, 0x81c2c92e47edaee6n, 0x92722c851482353bn, 0xa2bfe8a14cf10364n, 0xa81a664bbc423001n, 0xc24b8b70d0f89791n, 0xc76c51a30654be30n, 0xd192e819d6ef5218n, 0xd69906245565a910n, 0xf40e35855771202an, 0x106aa07032bbd1b8n, 0x19a4c116b8d2d0c8n, 0x1e376c085141ab53n, 0x2748774cdf8eeb99n, 0x34b0bcb5e19b48a8n, 0x391c0cb3c5c95a63n, 0x4ed8aa4ae3418acbn, 0x5b9cca4f7763e373n, 0x682e6ff3d6b2b8a3n, 0x748f82ee5defb2fcn, 0x78a5636f43172f60n, 0x84c87814a1f0ab72n, 0x8cc702081a6439ecn, 0x90befffa23631e28n, 0xa4506cebde82bde9n, 0xbef9a3f7b2c67915n, 0xc67178f2e372532bn, 0xca273eceea26619cn, 0xd186b8c721c0c207n, 0xeada7dd6cde0eb1en, 0xf57d4f7fee6ed178n, 0x06f067aa72176fban, 0x0a637dc5a2c898a6n, 0x113f9804bef90daen, 0x1b710b35131c471bn, 0x28db77f523047d84n, 0x32caab7b40c72493n, 0x3c9ebe0a15c9bebcn, 0x431d67c49c100d4cn, 0x4cc5d4becb3e42b6n, 0x597f299cfc657e2an, 0x5fcb6fab3ad6faecn, 0x6c44198c4a475817n];
  const ED_MASK64 = (1n << 64n) - 1n;
  const ED_H512 = [0x6a09e667f3bcc908n, 0xbb67ae8584caa73bn, 0x3c6ef372fe94f82bn, 0xa54ff53a5f1d36f1n,
    0x510e527fade682d1n, 0x9b05688c2b3e6c1fn, 0x1f83d9abfb41bd6bn, 0x5be0cd19137e2179n];
  function edRotr64(x, n) { n = BigInt(n); return ((x >> n) | (x << (64n - n))) & ED_MASK64; }
  function edSha512Bytes(data) {
    const l = data.length;
    const bitLen = BigInt(l) * 8n;
    const total = Math.ceil((l + 17) / 128) * 128;
    const msg = new Uint8Array(total);
    msg.set(data);
    msg[l] = 0x80;
    for (let i = 0; i < 8; i++) msg[total - 8 + i] = Number((bitLen >> BigInt(56 - 8 * i)) & 0xffn);
    const h = [...ED_H512];
    const w = new Array(80);
    for (let off = 0; off < total; off += 128) {
      for (let i = 0; i < 16; i++) {
        let v = 0n;
        for (let j = 0; j < 8; j++) v = (v << 8n) | BigInt(msg[off + i * 8 + j]);
        w[i] = v;
      }
      for (let i = 16; i < 80; i++) {
        const s0 = edRotr64(w[i - 15], 1) ^ edRotr64(w[i - 15], 8) ^ (w[i - 15] >> 7n);
        const s1 = edRotr64(w[i - 2], 19) ^ edRotr64(w[i - 2], 61) ^ (w[i - 2] >> 6n);
        w[i] = (w[i - 16] + s0 + w[i - 7] + s1) & ED_MASK64;
      }
      let a = h[0], b = h[1], c = h[2], d = h[3], e = h[4], f = h[5], g = h[6], hh = h[7];
      for (let i = 0; i < 80; i++) {
        const S1 = edRotr64(e, 14) ^ edRotr64(e, 18) ^ edRotr64(e, 41);
        const ch = (e & f) ^ (~e & g);
        const t1 = (hh + S1 + ch + ED_K512[i] + w[i]) & ED_MASK64;
        const S0 = edRotr64(a, 28) ^ edRotr64(a, 34) ^ edRotr64(a, 39);
        const mj = (a & b) ^ (a & c) ^ (b & c);
        const t2 = (S0 + mj) & ED_MASK64;
        hh = g; g = f; f = e; e = (d + t1) & ED_MASK64; d = c; c = b; b = a; a = (t1 + t2) & ED_MASK64;
      }
      h[0] = (h[0] + a) & ED_MASK64; h[1] = (h[1] + b) & ED_MASK64;
      h[2] = (h[2] + c) & ED_MASK64; h[3] = (h[3] + d) & ED_MASK64;
      h[4] = (h[4] + e) & ED_MASK64; h[5] = (h[5] + f) & ED_MASK64;
      h[6] = (h[6] + g) & ED_MASK64; h[7] = (h[7] + hh) & ED_MASK64;
    }
    const out = new Uint8Array(64);
    for (let i = 0; i < 8; i++)
      for (let j = 0; j < 8; j++) out[i * 8 + j] = Number((h[i] >> BigInt(56 - 8 * j)) & 0xffn);
    return out;
  }
  function edConcatBytes(parts) {
    const total = parts.reduce((n, p) => n + p.length, 0);
    const out = new Uint8Array(total);
    let o = 0;
    for (const p of parts) { out.set(p, o); o += p.length; }
    return out;
  }
  function edHexDecode(hex) {
    if (typeof hex !== "string" || hex.length % 2 !== 0 || !/^[0-9a-fA-F]*$/.test(hex)) return null;
    const out = new Uint8Array(hex.length / 2);
    for (let i = 0; i < out.length; i++) out[i] = parseInt(hex.slice(i * 2, i * 2 + 2), 16);
    return out;
  }
  // ---- Ed25519, extended coordinates (X:Y:T:Z), a = -1 -------------------
  const ED_Q = (1n << 255n) - 19n;
  const ED_L = (1n << 252n) + 27742317777372353535851937790883648493n;
  function edModPow(base, exp, mod) {
    let r = 1n;
    let b = ((base % mod) + mod) % mod;
    let e = exp;
    while (e > 0n) {
      if (e & 1n) r = (r * b) % mod;
      b = (b * b) % mod;
      e >>= 1n;
    }
    return r;
  }
  function edModInv(x) { return edModPow(x, ED_Q - 2n, ED_Q); }
  const ED_D = ((-121665n * edModInv(121666n)) % ED_Q + ED_Q) % ED_Q;
  const ED_I = edModPow(2n, (ED_Q - 1n) / 4n, ED_Q);
  function edFix(v) { return ((v % ED_Q) + ED_Q) % ED_Q; }
  function edXrecover(y) {
    const xx = edFix((y * y - 1n) * edModInv(edFix(ED_D * y * y + 1n)));
    let x = edModPow(xx, (ED_Q + 3n) / 8n, ED_Q);
    if ((x * x) % ED_Q !== xx) x = (x * ED_I) % ED_Q;
    if ((x * x) % ED_Q !== xx) return null;
    if (x & 1n) x = ED_Q - x;
    return x;
  }
  const ED_BY = (4n * edModInv(5n)) % ED_Q;
  const ED_BX = edXrecover(ED_BY);
  const ED_B = { X: ED_BX, Y: ED_BY, T: (ED_BX * ED_BY) % ED_Q, Z: 1n };
  function edGeAdd(p, q) {
    const A = (p.X * q.X) % ED_Q;
    const B = (p.Y * q.Y) % ED_Q;
    const C = (((p.T * ED_D) % ED_Q) * q.T) % ED_Q;
    const D = (p.Z * q.Z) % ED_Q;
    const E = edFix((((p.X + p.Y) % ED_Q) * ((q.X + q.Y) % ED_Q) % ED_Q) - A - B);
    const F = edFix(D - C);
    const G = edFix(D + C);
    const H = edFix(B + A);
    return { X: edFix(E * F), Y: edFix(G * H), T: edFix(E * H), Z: edFix(F * G) };
  }
  function edGeDouble(p) {
    const A = (p.X * p.X) % ED_Q;
    const B = (p.Y * p.Y) % ED_Q;
    const C = (2n * ((p.Z * p.Z) % ED_Q)) % ED_Q;
    const D = edFix(-A);
    const s = (p.X + p.Y) % ED_Q;
    const E = edFix(((s * s) % ED_Q) - A - B);
    const G = edFix(D + B);
    const F = edFix(G - C);
    const H = edFix(D - B);
    return { X: edFix(E * F), Y: edFix(G * H), T: edFix(E * H), Z: edFix(F * G) };
  }
  function edGeScalarmult(p, scalarBytes) {
    let q = { X: 0n, Y: 1n, T: 0n, Z: 1n };
    for (let i = 254; i >= 0; i--) {
      q = edGeDouble(q);
      if ((scalarBytes[Math.floor(i / 8)] >> (i % 8)) & 1) q = edGeAdd(q, p);
    }
    return q;
  }
  function edGeAffine(p) {
    const inv = edModInv(p.Z);
    return { x: edFix(p.X * inv), y: edFix(p.Y * inv) };
  }
  function edBytesLE(n, len) {
    const out = new Uint8Array(len);
    let v = n;
    for (let i = 0; i < len; i++) { out[i] = Number(v & 0xffn); v >>= 8n; }
    return out;
  }
  function edIntFromLE(bytes) {
    let v = 0n;
    for (let i = bytes.length - 1; i >= 0; i--) v = (v << 8n) | BigInt(bytes[i]);
    return v;
  }
  function edGeEncode(p) {
    const a = edGeAffine(p);
    const out = edBytesLE(a.y, 32);
    if (a.x & 1n) out[31] |= 0x80;
    return out;
  }
  function edGeDecode(bytes) {
    const b = new Uint8Array(bytes);
    const sign = (b[31] >> 7) & 1;
    b[31] &= 0x7f;
    const y = edIntFromLE(b);
    if (y >= ED_Q) return null;
    let x = edXrecover(y);
    if (x === null) return null;
    if (Number(x & 1n) !== sign) x = ED_Q - x;
    if (edFix(-x * x + y * y - 1n - ED_D * x * x * y * y) !== 0n) return null;
    return { X: x, Y: y, T: (x * y) % ED_Q, Z: 1n };
  }
  function edClamp(h32) {
    const a = new Uint8Array(h32);
    a[0] &= 248; a[31] &= 127; a[31] |= 64;
    return a;
  }
  N.sha512 = function (s) { return hexEncode(edSha512Bytes(toBytes(s))); };
  N.sha256File = function (p) {
    // The SHA-256 of a file's raw bytes, or "" when it cannot be read.
    try {
      const buf = needFs().readFileSync(p);
      return hexEncode(sha256Bytes(buf));
    } catch (e) { return ""; }
  };
  N.ed25519NewSeed = function () {
    // Fresh operating system entropy, never the seeded generator, and
    // "" when no operating system entropy is here.
    const b = new Uint8Array(32);
    if (typeof crypto !== "undefined" && crypto.getRandomValues) {
      crypto.getRandomValues(b);
      return hexEncode(b);
    }
    return "";
  };
  N.ed25519Publickey = function (seedHex) {
    const seed = edHexDecode(seedHex);
    if (!seed || seed.length !== 32) return "";
    const h = edSha512Bytes(seed);
    const a = edClamp(h.slice(0, 32));
    return hexEncode(edGeEncode(edGeScalarmult(ED_B, a)));
  };
  N.ed25519Sign = function (seedHex, msg) {
    const seed = edHexDecode(seedHex);
    if (!seed || seed.length !== 32) return "";
    const h = edSha512Bytes(seed);
    const a = edClamp(h.slice(0, 32));
    const pk = edGeEncode(edGeScalarmult(ED_B, a));
    const mb = toBytes(msg);
    const r = edIntFromLE(edSha512Bytes(edConcatBytes([h.slice(32, 64), mb]))) % ED_L;
    const Renc = edGeEncode(edGeScalarmult(ED_B, edBytesLE(r, 32)));
    const k = edIntFromLE(edSha512Bytes(edConcatBytes([Renc, pk, mb]))) % ED_L;
    const S = (r + k * edIntFromLE(a)) % ED_L;
    return hexEncode(edConcatBytes([Renc, edBytesLE(S, 32)]));
  };
  N.ed25519Verify = function (pkHex, msg, sigHex) {
    const pk = edHexDecode(pkHex);
    const sig = edHexDecode(sigHex);
    if (!pk || pk.length !== 32 || !sig || sig.length !== 64) return false;
    const R = edGeDecode(sig.slice(0, 32));
    const A = edGeDecode(pk);
    if (!R || !A) return false;
    const S = edIntFromLE(sig.slice(32, 64));
    if (S >= ED_L) return false;
    const mb = toBytes(msg);
    const k = edIntFromLE(edSha512Bytes(edConcatBytes([sig.slice(0, 32), pk, mb]))) % ED_L;
    const SB = edGeScalarmult(ED_B, sig.slice(32, 64));
    const hA = edGeScalarmult(A, edBytesLE(k, 32));
    const sum = edGeAdd(R, hA);
    const sAff = edGeAffine(SB), tAff = edGeAffine(sum);
    return sAff.x === tAff.x && sAff.y === tAff.y;
  };
  N.ed25519Fingerprint = function (pkHex) {
    const pk = edHexDecode(pkHex);
    if (!pk || pk.length !== 32) return "";
    return hexEncode(sha256Bytes(pk)).slice(0, 12);
  };
  N.hmacSha256 = function (key, msg) { return hexEncode(hmacSha256Bytes(toBytes(key), toBytes(msg))); };
  N.passwordHash = function (pw) {
    const salt = randomSalt();
    const dk = pbkdf2Sha256(toBytes(pw), salt, 100000);
    return "pbkdf2-sha256$100000$" + hexEncode(salt) + "$" + hexEncode(dk);
  };
  N.passwordCheck = function (pw, stored) {
    if (typeof stored !== "string") return false;
    const parts = stored.split("$");
    if (parts.length !== 4 || parts[0] !== "pbkdf2-sha256") return false;
    const iters = parseInt(parts[1], 10);
    if (!iters || iters < 1 || iters > 10000000) return false;
    if (parts[2].length !== 32 || parts[3].length !== 64) return false;
    if (!/^[0-9a-fA-F]+$/.test(parts[2]) || !/^[0-9a-fA-F]+$/.test(parts[3])) return false;
    const salt = hexDecode(parts[2]);
    const want = hexDecode(parts[3]);
    const got = pbkdf2Sha256(toBytes(pw), salt, iters);
    let diff = 0;
    for (let i = 0; i < 32; i++) diff |= got[i] ^ want[i];
    return diff === 0;
  };

  // -- ChaCha20-Poly1305 encryption -------------------------------------
  // ChaCha20-Poly1305 (RFC 8439) with empty AAD, in plain JavaScript.
  // chacha_encrypt() gives one line, the same shape as the C version:
  // chacha20-poly1305$<24 hex nonce>$<hex ciphertext>$<32 hex tag>.
  // Poly1305 uses BigInt, so the 130 bit arithmetic is exact.
  function rotl32(x, n) { return ((x << n) | (x >>> (32 - n))) >>> 0; }
  function chachaBlock(key, counter, nonce) {
    const st = new Uint32Array(16);
    st[0] = 0x61707865; st[1] = 0x3320646e; st[2] = 0x79622d32; st[3] = 0x6b206574;
    for (let i = 0; i < 8; i++) st[4 + i] = (key[i * 4] | (key[i * 4 + 1] << 8) | (key[i * 4 + 2] << 16) | (key[i * 4 + 3] << 24)) >>> 0;
    st[12] = counter >>> 0;
    for (let i = 0; i < 3; i++) st[13 + i] = (nonce[i * 4] | (nonce[i * 4 + 1] << 8) | (nonce[i * 4 + 2] << 16) | (nonce[i * 4 + 3] << 24)) >>> 0;
    const w = new Uint32Array(st);
    function qr(a, b, c, d) {
      w[a] = (w[a] + w[b]) >>> 0; w[d] = rotl32(w[d] ^ w[a], 16);
      w[c] = (w[c] + w[d]) >>> 0; w[b] = rotl32(w[b] ^ w[c], 12);
      w[a] = (w[a] + w[b]) >>> 0; w[d] = rotl32(w[d] ^ w[a], 8);
      w[c] = (w[c] + w[d]) >>> 0; w[b] = rotl32(w[b] ^ w[c], 7);
    }
    for (let i = 0; i < 10; i++) {
      qr(0, 4, 8, 12); qr(1, 5, 9, 13); qr(2, 6, 10, 14); qr(3, 7, 11, 15);
      qr(0, 5, 10, 15); qr(1, 6, 11, 12); qr(2, 7, 8, 13); qr(3, 4, 9, 14);
    }
    const out = new Uint8Array(64);
    for (let i = 0; i < 16; i++) {
      const v = (w[i] + st[i]) >>> 0;
      out[i * 4] = v & 0xff; out[i * 4 + 1] = (v >>> 8) & 0xff;
      out[i * 4 + 2] = (v >>> 16) & 0xff; out[i * 4 + 3] = (v >>> 24) & 0xff;
    }
    return out;
  }
  function chachaXor(key, nonce, counter, data) {
    const out = new Uint8Array(data.length);
    let off = 0;
    while (off < data.length) {
      const block = chachaBlock(key, counter, nonce);
      counter = (counter + 1) >>> 0;
      const n = Math.min(64, data.length - off);
      for (let i = 0; i < n; i++) out[off + i] = data[off + i] ^ block[i];
      off += n;
    }
    return out;
  }
  function poly1305Mac(key32, msg) {
    const P = (1n << 130n) - 5n;
    let r = 0n;
    for (let i = 0; i < 16; i++) r |= BigInt(key32[i]) << (8n * BigInt(i));
    r &= 0x0ffffffc0ffffffc0ffffffc0fffffffn;
    let s = 0n;
    for (let i = 0; i < 16; i++) s |= BigInt(key32[16 + i]) << (8n * BigInt(i));
    let h = 0n;
    for (let off = 0; off < msg.length; off += 16) {
      const chunk = msg.slice(off, off + 16);
      let n = 0n;
      for (let i = 0; i < chunk.length; i++) n |= BigInt(chunk[i]) << (8n * BigInt(i));
      n += 1n << (8n * BigInt(chunk.length));
      h = ((h + n) * r) % P;
    }
    const tag = (h + s) % (1n << 128n);
    const out = new Uint8Array(16);
    for (let i = 0; i < 16; i++) out[i] = Number((tag >> (8n * BigInt(i))) & 0xffn);
    return out;
  }
  function chachaPolyEncrypt(key, nonce, pt) {
    const block0 = chachaBlock(key, 0, nonce);
    const polyKey = block0.slice(0, 32);
    const ct = chachaXor(key, nonce, 1, pt);
    const padded = Math.ceil(ct.length / 16) * 16;
    const msg = new Uint8Array(padded + 16);
    msg.set(ct);
    for (let i = 0; i < 8; i++) msg[padded + 8 + i] = Number((BigInt(ct.length) >> (8n * BigInt(i))) & 0xffn);
    const tag = poly1305Mac(polyKey, msg);
    return { ct, tag };
  }
  function chachaPolyDecrypt(key, nonce, ct, tag) {
    const block0 = chachaBlock(key, 0, nonce);
    const polyKey = block0.slice(0, 32);
    const padded = Math.ceil(ct.length / 16) * 16;
    const msg = new Uint8Array(padded + 16);
    msg.set(ct);
    for (let i = 0; i < 8; i++) msg[padded + 8 + i] = Number((BigInt(ct.length) >> (8n * BigInt(i))) & 0xffn);
    const expect = poly1305Mac(polyKey, msg);
    let diff = 0;
    for (let i = 0; i < 16; i++) diff |= expect[i] ^ tag[i];
    if (diff) return null;
    return chachaXor(key, nonce, 1, ct);
  }
  function randomBytes(n) {
    const b = new Uint8Array(n);
    if (typeof crypto !== "undefined" && crypto.getRandomValues) {
      crypto.getRandomValues(b);
    } else {
      for (let i = 0; i < n; i++) b[i] = Math.floor(N._next_rand() * 256);
    }
    return b;
  }
  function fromBytes(bytes) {
    if (typeof TextDecoder !== "undefined") return new TextDecoder().decode(bytes);
    const s = Array.from(bytes, (b) => String.fromCharCode(b)).join("");
    return decodeURIComponent(escape(s));
  }
  function isHexKey(s) { return typeof s === "string" && /^[0-9a-fA-F]{64}$/.test(s); }
  N.chachaKey = function () { return hexEncode(randomBytes(32)); };
  N.chachaEncrypt = function (keyHex, text) {
    if (!isHexKey(keyHex)) return "";
    const key = hexDecode(keyHex);
    const nonce = randomBytes(12);
    const pt = toBytes(String(text));
    const out = chachaPolyEncrypt(key, nonce, pt);
    return "chacha20-poly1305$" + hexEncode(nonce) + "$" + hexEncode(out.ct) + "$" + hexEncode(out.tag);
  };
  N.chachaDecrypt = function (keyHex, data) {
    if (!isHexKey(keyHex) || typeof data !== "string") return "";
    const parts = data.split("$");
    if (parts.length !== 4 || parts[0] !== "chacha20-poly1305") return "";
    if (parts[1].length !== 24 || parts[3].length !== 32 || parts[2].length % 2 !== 0) return "";
    if (!/^[0-9a-fA-F]+$/.test(parts[1]) || !/^[0-9a-fA-F]+$/.test(parts[2]) || !/^[0-9a-fA-F]+$/.test(parts[3])) return "";
    const key = hexDecode(keyHex);
    const nonce = hexDecode(parts[1]);
    const ct = hexDecode(parts[2]);
    const tag = hexDecode(parts[3]);
    const pt = chachaPolyDecrypt(key, nonce, ct, tag);
    if (pt === null) return "";
    return fromBytes(pt);
  };
  N.passwordKey = function (pw, salt) {
    return hexEncode(pbkdf2Sha256(toBytes(String(pw)), toBytes(String(salt)), 100000));
  };

  // -- signed tokens ------------------------------------------------------
  // A token is one line, v1$<seconds>$<subject>$<hmac>, signed with
  // HMAC-SHA256 over "<kind>:<subject>:<seconds>". The kind is "csrf"
  // or "session", so one kind can never be replayed as the other.
  function authEscape(s) {
    return String(s).replace(/%/g, "%25").replace(/\$/g, "%24");
  }
  function authUnescape(s) {
    let out = "";
    for (let i = 0; i < s.length; i++) {
      if (s[i] === "%") {
        if (i + 2 >= s.length) return null;
        if (s[i + 1] === "2" && s[i + 2] === "5") { out += "%"; i += 2; }
        else if (s[i + 1] === "2" && s[i + 2] === "4") { out += "$"; i += 2; }
        else return null;
      } else {
        out += s[i];
      }
    }
    return out;
  }
  function authMake(kind, secret, subject) {
    const ts = Math.floor(Date.now() / 1000);
    const mac = N.hmacSha256(secret, kind + ":" + subject + ":" + ts);
    return "v1$" + ts + "$" + authEscape(subject) + "$" + mac;
  }
  function authSubject(token, kind, secret, expect, maxAge) {
    if (typeof token !== "string") return null;
    const parts = token.split("$");
    if (parts.length !== 4 || parts[0] !== "v1") return null;
    const tsStr = parts[1];
    if (!/^[0-9]+$/.test(tsStr)) return null;
    const ts = parseInt(tsStr, 10);
    if (parts[3].length !== 64 || !/^[0-9a-f]{64}$/.test(parts[3])) return null;
    if (maxAge < 0) return null;
    const now = Math.floor(Date.now() / 1000);
    if (ts > now || now - ts > maxAge) return null;
    const subject = authUnescape(parts[2]);
    if (subject === null) return null;
    if (expect && expect !== subject) return null;
    const mac = N.hmacSha256(secret, kind + ":" + subject + ":" + tsStr);
    let diff = 0;
    for (let i = 0; i < 64; i++) diff |= mac.charCodeAt(i) ^ parts[3].charCodeAt(i);
    if (diff !== 0) return null;
    return subject;
  }
  N.csrfToken = function (secret, session) { return authMake("csrf", secret, session); };
  N.csrfCheck = function (token, secret, session, maxAge) {
    if (!session) return false;
    return authSubject(token, "csrf", secret, session, maxAge) !== null;
  };
  N.sessionNew = function (secret, user) { return authMake("session", secret, user); };
  N.sessionUser = function (token, secret, maxAge) {
    const s = authSubject(token, "session", secret, "", maxAge);
    return s === null ? "" : s;
  };
  N.sessionValid = function (token, secret, maxAge) {
    return authSubject(token, "session", secret, "", maxAge) !== null;
  };

  // -- a small in-memory store ------------------------------------------
  // store() keeps a value under a name for the life of the program, and
  // recall() reads it back, or nothing when nothing was stored. A ui_
  // app keeps its state here, because a button handler cannot see a
  // top level name.
  const _store = new Map();
  N.store = function (k, v) { _store.set(String(k), v); return 1; };
  N.recall = function (k) { return _store.has(String(k)) ? _store.get(String(k)) : null; };

  // -- regex -------------------------------------------------------------
  N.re_match = function (pat, s) { return new RegExp(pat).test(s); };
  N.re_find = function (pat, s) {
    const m = s.match(new RegExp(pat));
    return m ? m[0] : "";
  };
  N.re_find_all = function (pat, s) {
    const m = s.match(new RegExp(pat, "g"));
    return m || [];
  };
  N.re_replace = function (pat, repl, s) {
    return s.replace(new RegExp(pat, "g"), repl.replace(/\$(\d)/g, "$$$$$1"));
  };
  N.re_split = function (pat, s) { return s.split(new RegExp(pat)); };
  N.re_groups = function (pat, s) {
    const m = s.match(new RegExp(pat));
    return m ? m.slice(1) : [];
  };

  // -- csv ---------------------------------------------------------------
  N.csv_parse = function (s) {
    return s.trim().split("\n").map((line) => line.split(","));
  };
  N.csv_parse_line = function (s) { return s.split(","); };
  N.csv_text = function (rows) {
    return rows.map((r) => r.join(",")).join("\n");
  };
  N.csv_quote = function (s) {
    if (/[",\n]/.test(s)) return '"' + s.replace(/"/g, '""') + '"';
    return s;
  };
  N.csv_dicts = function (rows) {
    if (rows.length === 0) return [];
    const head = rows[0];
    return rows.slice(1).map((r) => {
      const d = {};
      head.forEach((h, i) => { d[h] = r[i]; });
      return d;
    });
  };
  N.csv_from_dicts = function (dicts) {
    if (dicts.length === 0) return [];
    const head = Object.keys(dicts[0]);
    return [head, ...dicts.map((d) => head.map((h) => d[h]))];
  };

  // -- url and http (browser: fetch; Node: fetch too) --------------------
  N.url_encode = function (s) { return encodeURIComponent(s); };
  N.url_decode = function (s) {
    // A + in a form value means a space, like the C version.
    return decodeURIComponent(s.replace(/\+/g, " "));
  };
  // HTTP is async in JavaScript, so http_get gives back a Promise of
  // a record {status, body, headers}. Use it with await, or with
  // attempt() around a synchronous wrapper in Node.
  N.http_get = async function (url) {
    const r = await fetch(url);
    const body = await r.text();
    const headers = {};
    r.headers.forEach((v, k) => { headers[k] = v; });
    return { status: r.status, body: body, headers: headers };
  };
  N.http_post = async function (url, body) {
    const r = await fetch(url, { method: "POST", body: body });
    const text = await r.text();
    const headers = {};
    r.headers.forEach((v, k) => { headers[k] = v; });
    return { status: r.status, body: text, headers: headers };
  };
  N.http_status = async function (url) {
    const r = await fetch(url, { method: "HEAD" });
    return r.status;
  };
  N.http_headers = async function (url) {
    const r = await fetch(url, { method: "HEAD" });
    const headers = {};
    r.headers.forEach((v, k) => { headers[k] = v; });
    return headers;
  };
  N.resolve = function (host) {
    if (typeof require !== "undefined") {
      const dns = require("dns");
      return new Promise((resolve, reject) => {
        dns.lookup(host, (err, addr) => {
          if (err) reject(new Error("could not resolve " + host));
          else resolve(addr);
        });
      });
    }
    throw new Error("resolve() needs Node.js");
  };

  // -- concurrency -------------------------------------------------------
  // JavaScript is single-threaded, so a spawned recipe runs at once
  // and wait() gives back the result it stored. A channel is a plain
  // queue. This keeps programs that use threads and channels running,
  // in order, without real parallelism. A mutex is a no-op.
  N._threads = {};
  N._thread_n = 0;
  N._channels = {};
  N._channel_n = 0;
  N._mutexes = {};
  N._mutex_n = 0;
  N.spawn = function (fn, a, b) {
    const id = ++N._thread_n;
    let result;
    try {
      if (a === undefined) result = fn();
      else if (b === undefined) result = fn(a);
      else result = fn(a, b);
      N._threads[id] = { ok: true, value: result };
    } catch (e) {
      N._threads[id] = { ok: false, error: e.message };
    }
    return id;
  };
  N.wait = function (id) {
    const t = N._threads[id];
    if (!t) throw new Error("that thread is not running");
    if (!t.ok) throw new Error(t.error);
    return 1;
  };
  N.async = function (fn, a) {
    const id = ++N._thread_n;
    let result;
    try {
      result = a === undefined ? fn() : fn(a);
      N._threads[id] = { ok: true, value: result };
    } catch (e) {
      N._threads[id] = { ok: false, error: e.message };
    }
    return id;
  };
  N.await = function (id) {
    const t = N._threads[id];
    if (!t) throw new Error("that future is not running");
    if (!t.ok) throw new Error(t.error);
    return t.value;
  };
  N.channel = function () {
    const id = ++N._channel_n;
    N._channels[id] = [];
    return id;
  };
  N.send = function (ch, v) {
    const q = N._channels[ch];
    if (!q) throw new Error("that channel is not open");
    q.push(v);
    return 1;
  };
  N.recv = function (ch) {
    const q = N._channels[ch];
    if (!q) throw new Error("that channel is not open");
    if (q.length === 0) throw new Error("that channel is empty");
    return q.shift();
  };
  N.mutex = function () {
    const id = ++N._mutex_n;
    N._mutexes[id] = 1;
    return id;
  };
  N.lock = function (id) { return 1; };
  N.unlock = function (id) { return 1; };
  N._log_level = 1;
  N.log_set_level = function (n) { N._log_level = n; return 1; };
  N._log = function (tag, level, msg) {
    if (level < N._log_level) return 1;
    console.error("[" + tag + "] " + msg);
    return 1;
  };
  N.log_debug = function (m) { return N._log("debug", 0, m); };
  N.log_info = function (m) { return N._log("info", 1, m); };
  N.log_warn = function (m) { return N._log("warn", 2, m); };
  N.log_error = function (m) { return N._log("error", 3, m); };
  N.log_to_file = function (p) { return 1; };

  // -- web server (Node.js only) -----------------------------------------
  // serve(port, handler, count) starts a small HTTP server in the
  // background and gives back 1 at once, so the program can carry on
  // and fetch from it. The C version waits until it has answered
  // count requests; the JavaScript version keeps answering in the
  // background instead, because JavaScript cannot wait on the network
  // without freezing. A count of 0 runs until the program ends.
  N.serve = function (port, handler, count) {
    if (typeof require === "undefined") {
      throw new Error("serve() needs Node.js; a browser has no server");
    }
    const http = require("http");
    let served = 0;
    const server = http.createServer((req, res) => {
      let body = "";
      req.on("data", (chunk) => { body += chunk; });
      req.on("end", () => {
        const reqHeaders = {};
        for (const k of Object.keys(req.headers)) reqHeaders[k] = req.headers[k];
        const reqCookies = {};
        if (req.headers.cookie) {
          for (const part of req.headers.cookie.split(";")) {
            const eq = part.indexOf("=");
            if (eq > 0) {
              const name = part.slice(0, eq).trim();
              const val = part.slice(eq + 1).trim();
              if (name) reqCookies[name] = val;
            }
          }
        }
        const rawIp = req.socket.remoteAddress || "";
        const ip = rawIp.startsWith("::ffff:") ? rawIp.slice(7) : rawIp;
        const reqRec = { method: req.method, path: req.url, body: body, headers: reqHeaders, cookies: reqCookies, ip: ip };
        let out;
        try { out = handler(reqRec); } catch (e) {
          res.writeHead(500, { "Content-Type": "text/html" });
          res.end("<h1>Something went wrong</h1>");
          return;
        }
        let status = 200, type = "text/html", text = "", location = "", file = "";
        let extraHeaders = {};
        if (typeof out === "string") { text = out; }
        else if (out && typeof out === "object") {
          status = out.status !== undefined ? out.status : 200;
          type = out.type || "text/html";
          text = out.body || "";
          location = out.location || "";
          file = out.file || "";
          if (out.headers && typeof out.headers === "object") extraHeaders = out.headers;
        } else { text = render(out, false); }
        const reasons = { 200: "OK", 201: "Created", 302: "Found", 400: "Bad Request", 404: "Not Found", 429: "Too Many Requests", 500: "Internal Server Error" };
        const headers = { "Content-Type": type };
        if (location) headers.Location = location;
        for (const k of Object.keys(extraHeaders)) {
          const v = String(extraHeaders[k]);
          if (!/[\r\n]/.test(k) && !/[\r\n]/.test(v)) headers[k] = v;
        }
        if (file) {
          try {
            const fs = require("fs");
            const data = fs.readFileSync(file);
            headers["Content-Length"] = data.length;
            res.writeHead(status, reasons[status] || "OK", headers);
            res.end(data);
          } catch (e) {
            res.writeHead(404, { "Content-Type": "text/html" });
            res.end("<h1>Not found</h1>");
          }
        } else {
          headers["Content-Length"] = Buffer.byteLength(text);
          res.writeHead(status, reasons[status] || "OK", headers);
          res.end(text);
        }
        served += 1;
        if (count > 0 && served >= count) server.close();
      });
    });
    server.listen(port);
    return 1;
  };
  // Synchronous HTTP in Node, via curl, so a Roy program that fetches
  // a page can run in order. In a browser this throws, because a
  // browser cannot fetch synchronously.
  function syncHttp(method, url, body) {
    if (typeof require === "undefined") {
      throw new Error("http needs Node.js; a browser cannot fetch in order");
    }
    const cp = require("child_process");
    const args = ["-s", "-i", "-X", method, url];
    if (body !== undefined) args.push("--data", body);
    let out;
    try { out = cp.execFileSync("curl", args, { encoding: "utf8", maxBuffer: 64 * 1024 * 1024 }); }
    catch (e) {
      throw new Error("could not fetch " + url);
    }
    const headEnd = out.indexOf("\r\n\r\n");
    const head = out.slice(0, headEnd);
    const respBody = out.slice(headEnd + 4);
    const statusLine = head.split("\r\n")[0];
    const status = parseInt(statusLine.split(" ")[1], 10) || 0;
    const headers = {};
    for (const line of head.split("\r\n").slice(1)) {
      const i = line.indexOf(":");
      if (i > 0) headers[line.slice(0, i).trim().toLowerCase()] = line.slice(i + 1).trim();
    }
    return { status: status, body: respBody, headers: headers };
  }
  N.http_get_sync = function (url) { return syncHttp("GET", url); };
  N.http_post_sync = function (url, body) { return syncHttp("POST", url, body); };
  N.http_status_sync = function (url) { return syncHttp("HEAD", url).status; };
  N.http_headers_sync = function (url) { return syncHttp("HEAD", url).headers; };
  N.resolve_sync = function (host) {
    if (typeof require === "undefined") {
      throw new Error("resolve() needs Node.js");
    }
    try {
      const cp = require("child_process");
      const out = cp.execFileSync("getent", ["hosts", host], { encoding: "utf8" });
      const addr = out.trim().split(/\s+/)[0];
      if (!addr) throw new Error("could not resolve " + host);
      return addr;
    } catch (e) {
      throw new Error("could not resolve " + host);
    }
  };

  // -- database (in-memory) ----------------------------------------------
  // JavaScript has no sqlite built in, so the db_ builtins run on a
  // small in-memory store that reads the same SQL the C version reads:
  // CREATE TABLE, INSERT, SELECT, UPDATE, DELETE, DROP TABLE, and
  // BEGIN, COMMIT and ROLLBACK as no-ops. A database lives only while
  // the program runs; it is not saved to a file.
  N._dbs = {};
  N._db_n = 0;
  N.db_open = function (path) {
    const id = ++N._db_n;
    N._dbs[id] = { path: path, tables: {} };
    return id;
  };
  N.db_close = function (id) {
    delete N._dbs[id];
    return 1;
  };
  function dbTable(db, name) {
    const t = db.tables[name];
    if (!t) throw new Error("that query failed: no such table: " + name);
    return t;
  }
  function dbValue(v) {
    if (v === null || v === undefined) return null;
    if (typeof v === "number" || typeof v === "boolean") return v;
    if (typeof v === "string") return v;
    return String(v);
  }
  function dbExec(db, sql, params) {
    let p = 0;
    sql = sql.replace(/\?/g, () => {
      const v = params[p++];
      if (v === null || v === undefined) return "NULL";
      if (typeof v === "string") return "'" + v.replace(/'/g, "''") + "'";
      return String(v);
    });
    const s = sql.trim();
    let m;
    if (/^create table/i.test(s)) {
      m = s.match(/create table (?:if not exists )?(\w+)\s*\((.+)\)/i);
      if (!m) throw new Error("that query failed: " + s);
      const name = m[1];
      const cols = m[2].split(",").map((c) => c.trim().split(/\s+/)[0]);
      if (!db.tables[name]) db.tables[name] = { cols: cols, rows: [] };
      return 1;
    }
    if (/^drop table/i.test(s)) {
      m = s.match(/drop table (?:if exists )?(\w+)/i);
      if (m) delete db.tables[m[1]];
      return 1;
    }
    if (/^insert into/i.test(s)) {
      m = s.match(/insert into (\w+)(?:\s*\(([^)]+)\))?\s*values\s*\((.+)\)/i);
      if (!m) throw new Error("that query failed: " + s);
      const t = dbTable(db, m[1]);
      const cols = m[2] ? m[2].split(",").map((c) => c.trim()) : t.cols;
      const vals = splitVals(m[3]);
      const row = {};
      cols.forEach((c, i) => { row[c] = parseVal(vals[i]); });
      t.rows.push(row);
      return 1;
    }
    if (/^update/i.test(s)) {
      m = s.match(/update (\w+)\s+set\s+(.+?)(?:\s+where\s+(.+))?$/i);
      if (!m) throw new Error("that query failed: " + s);
      const t = dbTable(db, m[1]);
      const sets = m[2].split(",").map((a) => a.trim().split(/\s*=\s*/));
      let n = 0;
      for (const row of t.rows) {
        if (m[3] && !dbWhere(row, m[3])) continue;
        for (const [k, v] of sets) row[k] = parseVal(v);
        n += 1;
      }
      return 1;
    }
    if (/^delete from/i.test(s)) {
      m = s.match(/delete from (\w+)(?:\s+where\s+(.+))?$/i);
      if (!m) throw new Error("that query failed: " + s);
      const t = dbTable(db, m[1]);
      const before = t.rows.length;
      t.rows = t.rows.filter((row) => !(m[2] ? dbWhere(row, m[2]) : true));
      return 1;
    }
    if (/^(begin|commit|rollback)/i.test(s)) return 1;
    throw new Error("that query failed: " + s);
  }
  function splitVals(s) {
    const out = [];
    let cur = "", inStr = false;
    for (let i = 0; i < s.length; i++) {
      const c = s[i];
      if (c === "'" && (i === 0 || s[i - 1] !== "'")) { inStr = !inStr; cur += c; }
      else if (c === "," && !inStr) { out.push(cur.trim()); cur = ""; }
      else cur += c;
    }
    if (cur.trim() !== "") out.push(cur.trim());
    return out;
  }
  function parseVal(s) {
    if (s === undefined) return null;
    s = s.trim();
    if (s === "NULL") return null;
    if (s.startsWith("'") && s.endsWith("'")) return s.slice(1, -1).replace(/''/g, "'");
    const n = Number(s);
    if (!isNaN(n) && s !== "") return n;
    return s;
  }
  function dbWhere(row, cond) {
    const m = cond.trim().match(/^(\w+)\s*(=|!=|<>|<|>|<=|>=)\s*(.+)$/);
    if (!m) return true;
    const left = dbValue(row[m[1]]);
    const right = parseVal(m[3]);
    if (m[2] === "=") return left == right;
    if (m[2] === "!=" || m[2] === "<>") return left != right;
    if (m[2] === "<") return left < right;
    if (m[2] === ">") return left > right;
    if (m[2] === "<=") return left <= right;
    if (m[2] === ">=") return left >= right;
    return true;
  }
  function dbSelect(db, sql, params) {
    let p = 0;
    sql = sql.replace(/\?/g, () => {
      const v = params[p++];
      if (v === null || v === undefined) return "NULL";
      if (typeof v === "string") return "'" + v.replace(/'/g, "''") + "'";
      return String(v);
    });
    const m = sql.trim().match(/select\s+(.+?)\s+from\s+(\w+)(?:\s+where\s+(.+?))?(?:\s+order by\s+(\w+)(?:\s+(asc|desc))?)?$/i);
    if (!m) throw new Error("that query failed: " + sql);
    const t = dbTable(db, m[2]);
    let rows = t.rows.filter((row) => (!m[3] || dbWhere(row, m[3])));
    if (m[4]) {
      const key = m[4];
      const desc = m[5] && m[5].toLowerCase() === "desc";
      rows = [...rows].sort((a, b) => {
        if (a[key] < b[key]) return desc ? 1 : -1;
        if (a[key] > b[key]) return desc ? -1 : 1;
        return 0;
      });
    }
    const cols = m[1].trim();
    if (cols === "*") return rows.map((r) => Object.assign({}, r));
    const wanted = cols.split(",").map((c) => c.trim());
    return rows.map((r) => {
      const out = {};
      for (const c of wanted) out[c] = r[c];
      return out;
    });
  }
  N.db_exec = function (id, sql) {
    const db = N._dbs[id];
    if (!db) throw new Error("that database is not open");
    return dbExec(db, sql, []);
  };
  N.db_query = function (id, sql) {
    const db = N._dbs[id];
    if (!db) throw new Error("that database is not open");
    if (/^\s*select/i.test(sql)) return dbSelect(db, sql, []);
    return dbExec(db, sql, []);
  };
  N.db_param = function (id, sql, args) {
    const db = N._dbs[id];
    if (!db) throw new Error("that database is not open");
    if (/^\s*select/i.test(sql)) return dbSelect(db, sql, args);
    return dbExec(db, sql, args);
  };
  N.db_begin = function (id) { return 1; };
  N.db_commit = function (id) { return 1; };
  N.db_rollback = function (id) { return 1; };
  // Roy walks a list, an array, a set, text, or a record (its keys).
  // This gives back something a for...of loop can walk.
  N.iter = function (v) {
    if (Array.isArray(v)) return v;
    if (v instanceof Set) return [...v];
    if (typeof v === "string") return [...v];
    if (typeof v === "object" && v !== null) return Object.keys(v);
    return v;
  };

  // -- files (Node.js only; a browser has no files) --------------------
  // Every file call gives back 1 when it worked, like the C version.
  // In a browser these throw a clear sentence instead of failing oddly.
  function needFs() {
    if (typeof require !== "undefined") return require("fs");
    throw new Error("files need Node.js; a browser has no files");
  }
  // Wrap a Node file error in a plain Roy sentence, like the C version.
  function fileErr(fn, path, e) {
    if (e && e.code === "ENOENT") {
      throw new Error(fn + "() could not read that file; check the path");
    }
    throw new Error(fn + "() could not use that file: " + (e ? e.message : path));
  }
  N.read_file = function (p) {
    try { return needFs().readFileSync(p, "utf8"); }
    catch (e) { fileErr("read_file", p, e); }
  };
  N.write_file = function (p, s) {
    try { needFs().writeFileSync(p, s); return 1; }
    catch (e) { fileErr("write_file", p, e); }
  };
  N.file_exists = function (p) {
    try { return needFs().existsSync(p); } catch (e) { return false; }
  };
  N.delete_file = function (p) {
    // 1 when it went, 0 when it did not, like the C version. It never
    // fails with a sentence for a missing file.
    try { return needFs().unlinkSync(p) === undefined ? 1 : 1; }
    catch (e) { return 0; }
  };
  N.file_size = function (p) {
    try { return needFs().statSync(p).size; }
    catch (e) { fileErr("file_size", p, e); }
  };
  N.read_lines = function (p) {
    return N.read_file(p).split("\n");
  };
  N.write_lines = function (p, lines) {
    // Each line gets its own newline, like the C version.
    N.write_file(p, lines.map((l) => l + "\n").join(""));
    return 1;
  };
  N.append_lines = function (p, lines) {
    N.write_append(p, lines.map((l) => l + "\n").join(""));
    return 1;
  };
  N.write_append = function (p, s) {
    try { needFs().appendFileSync(p, s); return 1; }
    catch (e) { fileErr("write_append", p, e); }
  };
  N.line_count = function (p) {
    const s = N.read_file(p);
    if (s === "") return 0;
    return s.split("\n").length - (s.endsWith("\n") ? 1 : 0);
  };
  N.line_at = function (p, i) {
    const lines = N.read_lines(p);
    return lines[i] !== undefined ? lines[i] : "";
  };
  N.path_join = function (a, b) { return a.replace(/\/$/, "") + "/" + b; };
  N.path_base = function (p) { return p.split("/").pop(); };
  N.path_dir = function (p) {
    const i = p.lastIndexOf("/");
    return i >= 0 ? p.slice(0, i) : ".";
  };
  N.path_ext = function (p) {
    const base = N.path_base(p);
    const i = base.lastIndexOf(".");
    return i >= 0 ? base.slice(i) : "";
  };
  N.path_abs = function (p) { return p; };
  N.list_dir = function (p) {
    try { return needFs().readdirSync(p); }
    catch (e) { fileErr("list_dir", p, e); }
  };
  N.is_dir = function (p) {
    try { return needFs().statSync(p).isDirectory(); } catch (e) { return false; }
  };
  N.make_dir = function (p) {
    try { needFs().mkdirSync(p, { recursive: true }); return 1; }
    catch (e) { fileErr("make_dir", p, e); }
  };
  N.rmdir = function (p) {
    try { needFs().rmdirSync(p); return 1; }
    catch (e) { fileErr("rmdir", p, e); }
  };
  N.rename_file = function (a, b) {
    // 1 when it went, 0 when it did not, like the C version.
    try { needFs().renameSync(a, b); return 1; }
    catch (e) { return 0; }
  };
  N.copy_file = function (a, b) {
    // 1 when it went, 0 when it did not, like the C version.
    try { needFs().copyFileSync(a, b); return 1; }
    catch (e) { return 0; }
  };
  N.csv_read = function (p) { return N.csv_parse(N.read_file(p)); };
  N.csv_write = function (p, rows) {
    N.write_file(p, N.csv_text(rows));
    return 1;
  };
  N.tmp_dir = function () {
    if (typeof process !== "undefined" && process.env.TMPDIR) return process.env.TMPDIR;
    return "/tmp";
  };

  // -- input and output ------------------------------------------------
  N.warn = function (s) {
    console.error(text(s));
    return 1;
  };
  N._linebuf = null;
  N._read_answer = function () {
    if (typeof require === "undefined") return null;
    const fs = require("fs");
    if (N._linebuf === null) {
      const buf = Buffer.alloc(65536);
      let all = "";
      let n;
      while ((n = fs.readSync(0, buf, 0, 65536, null)) > 0) {
        all += buf.slice(0, n).toString("utf8");
        if (all.includes("\n")) break;
      }
      N._linebuf = all;
    }
    if (N._linebuf === "") return null;
    const i = N._linebuf.indexOf("\n");
    let line;
    if (i < 0) { line = N._linebuf; N._linebuf = ""; }
    else { line = N._linebuf.slice(0, i); N._linebuf = N._linebuf.slice(i + 1); }
    return line.replace(/\r$/, "");
  };
  N.read_line = function () {
    if (typeof require !== "undefined") {
      const line = N._read_answer();
      return line === null ? "" : line;
    }
    throw new Error("read_line() needs a terminal; a browser has none");
  };
  N.read_stdin = function () {
    if (typeof require !== "undefined") {
      return require("fs").readFileSync(0, "utf8");
    }
    throw new Error("read_stdin() needs a terminal; a browser has none");
  };
  N.ask = function (q) {
    if (typeof require !== "undefined") {
      process.stdout.write(text(q));
      return N.read_line();
    }
    throw new Error("ask() needs a terminal; a browser has none");
  };
  N.ask_bool = function (q) {
    const a = N.ask(q).trim().toLowerCase();
    return a === "yes" || a === "y" || a === "true" || a === "1";
  };
  N.ask_int = function (q) {
    for (;;) {
      process.stdout.write(text(q));
      const a = N._read_answer();
      if (a === null) N._fail("the answers ran out while Roy was waiting for a number\n  fix: type a number, or check the program gets enough answers");
      const t = a.trim();
      if (/^[+-]?\d+$/.test(t)) return parseInt(t, 10);
      console.log("please type a number");
    }
  };
  N.ask_float = function (q) {
    for (;;) {
      process.stdout.write(text(q));
      const a = N._read_answer();
      if (a === null) N._fail("the answers ran out while Roy was waiting for a number\n  fix: type a number, or check the program gets enough answers");
      const t = a.trim();
      if (t !== "" && !isNaN(Number(t))) return Number(t);
      console.log("please type a number");
    }
  };
  N.ask_text = function (q) { return N.ask(q); };
  N.sign = function (x) { return x > 0 ? 1 : x < 0 ? -1 : 0; };
  N.str_repeat = function (s, n) { return s.repeat(n); };
  N.chdir = function (p) {
    if (typeof process !== "undefined" && process.chdir) {
      try { process.chdir(p); return 1; } catch (e) { return 0; }
    }
    return 0;
  };

  // -- platform ----------------------------------------------------------
  N.platform = function () {
    if (typeof window !== "undefined") return "web";
    if (typeof process !== "undefined") return "node";
    return "js";
  };
  N.cwd = function () { return ""; };
  N.env_var = function (k) { return ""; };
  N.set_env = function (k, v) { return 1; };
  N.run_command = function (cmd) {
    // A shell command, run and waited for. Gives back a record with
    // code, out and err, like the C version. Needs Node.js; in a
    // browser there is no shell to run.
    if (typeof require === "undefined") {
      return { code: 1, out: "", err: "run_command() needs Node.js" };
    }
    try {
      const cp = require("child_process");
      const r = cp.spawnSync(String(cmd), { shell: true, encoding: "utf8" });
      return {
        code: (r.status === null || r.status === undefined) ? 1 : r.status,
        out: r.stdout || "",
        err: r.stderr || (r.error ? String(r.error.message || r.error) : "")
      };
    } catch (e) {
      return { code: 1, out: "", err: String(e && e.message || e) };
    }
  };
  N.memory_used = function () {
    // In Node, the live heap size; in a browser there is no measure.
    // The C version counts Roy allocations, so the number differs.
    if (typeof process !== "undefined" && process.memoryUsage) {
      return process.memoryUsage().heapUsed;
    }
    return 0;
  };
  N.copy = function (v) { return JSON.parse(JSON.stringify(v)); };
  N.exit = function (code) {
    if (typeof process !== "undefined") process.exit(code);
  };
  N.sleep = function (n) {
    const end = Date.now() + n * 1000;
    while (Date.now() < end) { /* busy wait, like the C version */ }
    return 1;
  };

  return N;
})();

// In Node, expose Roy on the global object; in a browser it is a plain
// global from the script tag.
if (typeof module !== "undefined" && module.exports) module.exports = Roy;
