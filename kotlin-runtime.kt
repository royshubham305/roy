package __PACKAGE__

import android.app.Activity
import android.content.Intent
import android.graphics.Color
import android.graphics.Typeface
import android.graphics.drawable.GradientDrawable
import android.net.Uri
import android.os.Bundle
import android.util.Log
import android.view.View
import android.view.ViewGroup
import android.widget.ArrayAdapter
import android.widget.Button
import android.widget.EditText
import android.widget.ImageView
import android.widget.LinearLayout
import android.widget.ScrollView
import android.widget.Spinner
import android.widget.TextView
import android.widget.Toast
import org.json.JSONArray
import org.json.JSONObject
import java.time.Instant
import java.time.LocalDate
import java.time.ZoneId
import java.time.format.DateTimeFormatter
import java.util.UUID
import kotlin.random.Random

// Roy values in Kotlin: int is Long, num is Double, str is String,
// bool is Boolean, nothing is null, list is MutableList<Any?>,
// dict is LinkedHashMap<String, Any?>, set is LinkedHashSet<Any?>.
// A [int] array is a MutableList<Long>, same shape as a list.
// Only the builtins the Kotlin target knows are here; anything else
// is a compile error from the generator, never a missing method.
object Roy {
    // -- values and printing ------------------------------------------
    fun render(v: Any?, asJson: Boolean): String {
        if (v == null) return if (asJson) "null" else "nothing"
        if (v is Boolean) return v.toString()
        if (v is Double) {
            if (asJson) return v.toString()
            if (!v.isInfinite() && !v.isNaN() && v == kotlin.math.floor(v)) return v.toLong().toString()
            return v.toString()
        }
        if (v is Number) return v.toString()
        if (v is String) return if (asJson) JSONObject.quote(v) else v
        if (v is List<*>) return "[" + v.joinToString(",") { render(it, true) } + "]"
        if (v is Set<*>) return "[" + v.joinToString(",") { render(it, true) } + "]"
        if (v is Map<*, *>) {
            val inner = v.entries.joinToString(",") { JSONObject.quote(it.key.toString()) + ":" + render(it.value, true) }
            return "{$inner}"
        }
        return v.toString()
    }

    fun text(v: Any?): String = render(v, false)

    fun describe(v: Any?): String {
        if (v == null) return "nothing"
        if (v is Boolean) return v.toString()
        if (v is Number) return "the number " + render(v, false)
        if (v is String) return "the text \"$v\""
        if (v is List<*>) {
            var s = "a list with " + v.size + if (v.size == 1) " item" else " items"
            if (v.isNotEmpty()) s += ": " + v.take(3).joinToString(", ") { describe(it) }
            if (v.size > 3) s += ", and more"
            return s
        }
        if (v is Set<*>) {
            val arr = v.toList()
            var s = "a set with " + arr.size + if (arr.size == 1) " member" else " members"
            if (arr.isNotEmpty()) s += ": " + arr.take(3).joinToString(", ") { describe(it) }
            if (arr.size > 3) s += ", and more"
            return s
        }
        if (v is Map<*, *>) {
            var s = "a record with " + v.size + if (v.size == 1) " key" else " keys"
            if (v.isNotEmpty()) s += ": " + v.keys.take(3).joinToString(", ")
            if (v.size > 3) s += ", and more"
            return s
        }
        return "nothing"
    }

    fun print(vararg args: Any?): Long {
        Log.d("Roy", args.joinToString(" ") { text(it) })
        return 1L
    }

    fun say(vararg args: Any?): Long = print(*args)

    fun warn(msg: Any?): Long {
        Log.w("Roy", text(msg))
        return 1L
    }

    // -- numbers --------------------------------------------------------
    fun num(v: Any?): Double = when (v) {
        is Number -> v.toDouble()
        is String -> v.toDoubleOrNull() ?: 0.0
        is Boolean -> if (v) 1.0 else 0.0
        else -> 0.0
    }

    fun long(v: Any?): Long = when (v) {
        is Number -> v.toLong()
        is String -> v.toLongOrNull() ?: 0L
        is Boolean -> if (v) 1L else 0L
        else -> 0L
    }

    fun plus(a: Any?, b: Any?): Any? {
        if (a is String || b is String) return text(a) + text(b)
        if (a is Double || b is Double) return num(a) + num(b)
        return long(a) + long(b)
    }

    fun minus(a: Any?, b: Any?): Any? = if (a is Double || b is Double) num(a) - num(b) else long(a) - long(b)
    fun times(a: Any?, b: Any?): Any? = if (a is Double || b is Double) num(a) * num(b) else long(a) * long(b)

    fun div(a: Any?, b: Any?): Any? {
        val d = num(b)
        if (d == 0.0) throw RuntimeException("division by zero\n  fix: check that the number you divide by is not 0 first")
        return num(a) / d
    }

    fun idiv(a: Any?, b: Any?): Any? {
        val d = long(b)
        if (d == 0L) throw RuntimeException("division by zero\n  fix: check that the number you divide by is not 0 first")
        return long(a) / d
    }

    fun mod(a: Any?, b: Any?): Any? {
        if (a is Double || b is Double) {
            val d = num(b)
            if (d == 0.0) throw RuntimeException("division by zero\n  fix: check that the number you divide by is not 0 first")
            return num(a) % d
        }
        val d = long(b)
        if (d == 0L) throw RuntimeException("division by zero\n  fix: check that the number you divide by is not 0 first")
        return long(a) % d
    }

    fun neg(v: Any?): Any? = if (v is Double) -v else -long(v)

    fun eq(a: Any?, b: Any?): Boolean {
        if (a == null || b == null) return a == b
        if (a is Number && b is Number) return num(a) == num(b)
        return a == b
    }

    fun lt(a: Any?, b: Any?): Boolean = num(a) < num(b)
    fun gt(a: Any?, b: Any?): Boolean = num(a) > num(b)
    fun le(a: Any?, b: Any?): Boolean = num(a) <= num(b)
    fun ge(a: Any?, b: Any?): Boolean = num(a) >= num(b)

    fun truthy(v: Any?): Boolean = when (v) {
        null -> false
        is Boolean -> v
        is Number -> v.toDouble() != 0.0
        is String -> v.isNotEmpty()
        is Collection<*> -> v.isNotEmpty()
        is Map<*, *> -> v.isNotEmpty()
        else -> true
    }

    fun abs(v: Any?): Any? = if (v is Double) kotlin.math.abs(v) else kotlin.math.abs(long(v))
    fun sqrt(v: Any?): Double = kotlin.math.sqrt(num(v))
    fun floor(v: Any?): Double = kotlin.math.floor(num(v))
    fun ceil(v: Any?): Double = kotlin.math.ceil(num(v))
    fun round(v: Any?): Double = kotlin.math.round(num(v))
    fun pow(a: Any?, b: Any?): Double = Math.pow(num(a), num(b))
    fun sin(v: Any?): Double = kotlin.math.sin(num(v))
    fun cos(v: Any?): Double = kotlin.math.cos(num(v))
    fun tan(v: Any?): Double = kotlin.math.tan(num(v))
    fun asin(v: Any?): Double = kotlin.math.asin(num(v))
    fun acos(v: Any?): Double = kotlin.math.acos(num(v))
    fun atan(v: Any?): Double = kotlin.math.atan(num(v))
    fun atan2(a: Any?, b: Any?): Double = kotlin.math.atan2(num(a), num(b))
    fun sinh(v: Any?): Double = kotlin.math.sinh(num(v))
    fun cosh(v: Any?): Double = kotlin.math.cosh(num(v))
    fun tanh(v: Any?): Double = kotlin.math.tanh(num(v))
    fun log(v: Any?): Double = kotlin.math.ln(num(v))
    fun log2(v: Any?): Double = kotlin.math.log2(num(v))
    fun exp(v: Any?): Double = kotlin.math.exp(num(v))
    fun cbrt(v: Any?): Double = kotlin.math.cbrt(num(v))
    fun hypot(a: Any?, b: Any?): Double = kotlin.math.hypot(num(a), num(b))
    fun min(a: Any?, b: Any?): Any? = if (a is Double || b is Double) minOf(num(a), num(b)) else minOf(long(a), long(b))
    fun max(a: Any?, b: Any?): Any? = if (a is Double || b is Double) maxOf(num(a), num(b)) else maxOf(long(a), long(b))
    fun sign(v: Any?): Long = if (num(v) > 0) 1L else if (num(v) < 0) -1L else 0L
    fun isNan(v: Any?): Boolean = (v as? Double)?.isNaN() ?: false
    fun isInf(v: Any?): Boolean = (v as? Double)?.isInfinite() ?: false
    fun gcd(a: Any?, b: Any?): Long {
        var x = kotlin.math.abs(long(a))
        var y = kotlin.math.abs(long(b))
        while (y != 0L) { val t = x % y; x = y; y = t }
        return x
    }
    fun lcm(a: Any?, b: Any?): Long {
        val g = gcd(a, b)
        if (g == 0L) return 0L
        return kotlin.math.abs(long(a) / g * long(b))
    }
    fun clamp(v: Any?, lo: Any?, hi: Any?): Any? {
        if (v is Double || lo is Double || hi is Double) return num(v).coerceIn(num(lo), num(hi))
        return long(v).coerceIn(long(lo), long(hi))
    }
    fun pi(): Double = kotlin.math.PI
    fun e(): Double = kotlin.math.E

    // -- lists, dicts, sets ---------------------------------------------
    fun list(): MutableList<Any?> = mutableListOf()
    fun dict(): LinkedHashMap<String, Any?> = linkedMapOf()
    fun ints(n: Any?): MutableList<Long> = MutableList(long(n).toInt().coerceAtLeast(0)) { 0L }
    fun floats(n: Any?): MutableList<Double> = MutableList(long(n).toInt().coerceAtLeast(0)) { 0.0 }
    fun strs(n: Any?): MutableList<String> = MutableList(long(n).toInt().coerceAtLeast(0)) { "" }
    fun bools(n: Any?): MutableList<Boolean> = MutableList(long(n).toInt().coerceAtLeast(0)) { false }
    fun set(): LinkedHashSet<Any?> = linkedSetOf()

    fun len(v: Any?): Long = when (v) {
        is String -> v.length.toLong()
        is Collection<*> -> v.size.toLong()
        is Map<*, *> -> v.size.toLong()
        null -> 0L
        else -> throw RuntimeException("len() needs text, a list or a record")
    }

    fun at(v: Any?, i: Any?): Any? = when (v) {
        is String -> {
            val idx = long(i).toInt()
            if (idx < 0 || idx >= v.length) throw RuntimeException("index out of range")
            v[idx].toString()
        }
        is List<*> -> {
            val idx = long(i).toInt()
            if (idx < 0 || idx >= v.size) throw RuntimeException("index out of range")
            v[idx]
        }
        is Map<*, *> -> {
            val k = text(i)
            if (!v.containsKey(k)) throw RuntimeException("no key $k")
            v[k]
        }
        else -> throw RuntimeException("cannot index that value")
    }

    fun setAt(v: Any?, i: Any?, value: Any?) {
        when (v) {
            is MutableList<*> -> {
                @Suppress("UNCHECKED_CAST")
                (v as MutableList<Any?>)[long(i).toInt()] = value
            }
            is MutableMap<*, *> -> {
                @Suppress("UNCHECKED_CAST")
                (v as MutableMap<String, Any?>)[text(i)] = value
            }
            else -> throw RuntimeException("cannot store into that value")
        }
    }

    fun iter(v: Any?): Iterable<Any?> = when (v) {
        is Iterable<*> -> @Suppress("UNCHECKED_CAST") (v as Iterable<Any?>)
        is Map<*, *> -> @Suppress("UNCHECKED_CAST") (v.keys as Iterable<Any?>)
        is String -> v.map { it.toString() }
        else -> throw RuntimeException("cannot walk that value")
    }

    fun range(a: Any?, b: Any? = null, c: Any? = null): List<Long> {
        val start: Long
        val end: Long
        val step: Long
        if (b == null) { start = 0L; end = long(a); step = 1L } else if (c == null) { start = long(a); end = long(b); step = 1L } else { start = long(a); end = long(b); step = long(c) }
        if (step == 0L) throw RuntimeException("range() step cannot be zero")
        val out = mutableListOf<Long>()
        var i = start
        if (step > 0) while (i < end) { out.add(i); i += step } else while (i > end) { out.add(i); i += step }
        return out
    }

    @Suppress("UNCHECKED_CAST")
    fun push(xs: Any?, v: Any?): Long {
        (xs as MutableList<Any?>).add(v)
        return 1L
    }

    @Suppress("UNCHECKED_CAST")
    fun pop(xs: Any?): Any? {
        val l = xs as MutableList<Any?>
        if (l.isEmpty()) throw RuntimeException("pop() on an empty list")
        return l.removeAt(l.size - 1)
    }

    @Suppress("UNCHECKED_CAST")
    fun insert(xs: Any?, i: Any?, v: Any?): Long {
        (xs as MutableList<Any?>).add(long(i).toInt(), v)
        return 1L
    }

    @Suppress("UNCHECKED_CAST")
    fun remove(xs: Any?, i: Any?): Any? = (xs as MutableList<Any?>).removeAt(long(i).toInt())

    @Suppress("UNCHECKED_CAST")
    fun clear(xs: Any?): Long {
        (xs as MutableList<Any?>).clear()
        return 1L
    }

    @Suppress("UNCHECKED_CAST")
    fun slice(xs: Any?, lo: Any?, hi: Any?): MutableList<Any?> {
        val l = xs as List<Any?>
        val a = long(lo).toInt().coerceIn(0, l.size)
        val b = long(hi).toInt().coerceIn(0, l.size)
        return if (b <= a) mutableListOf() else l.subList(a, b).toMutableList()
    }

    @Suppress("UNCHECKED_CAST")
    fun concat(a: Any?, b: Any?): MutableList<Any?> {
        val out = mutableListOf<Any?>()
        out.addAll(a as List<Any?>)
        out.addAll(b as List<Any?>)
        return out
    }

    fun indexOf(xs: Any?, v: Any?): Long {
        if (xs is String) return xs.indexOf(text(v)).toLong()
        if (xs is List<*>) {
            var idx = 0
            for (item in xs) {
                if (eq(item, v)) return idx.toLong()
                idx++
            }
            return -1L
        }
        throw RuntimeException("index_of() needs a list or text")
    }

    fun containsItem(xs: Any?, v: Any?): Boolean = when (xs) {
        is String -> xs.contains(text(v))
        is List<*> -> xs.any { eq(it, v) }
        is Set<*> -> xs.any { eq(it, v) }
        else -> false
    }

    fun has(d: Any?, k: Any?): Boolean = (d as? Map<*, *>)?.containsKey(text(k)) ?: false

    fun get(d: Any?, k: Any?, spare: Any?): Any? {
        val m = d as? Map<*, *> ?: throw RuntimeException("get() needs a record")
        return m[text(k)] ?: spare
    }

    @Suppress("UNCHECKED_CAST")
    fun delKey(d: Any?, k: Any?): Long {
        (d as MutableMap<String, Any?>).remove(text(k))
        return 1L
    }

    fun keys(d: Any?): MutableList<Any?> = (d as Map<*, *>).keys.map { it as Any? }.toMutableList()
    fun keyAt(d: Any?, i: Any?): Any? = keys(d)[long(i).toInt()]
    fun values(d: Any?): MutableList<Any?> = (d as Map<*, *>).values.map { it as Any? }.toMutableList()

    fun items(d: Any?): MutableList<Any?> {
        val out = mutableListOf<Any?>()
        for ((k, v) in d as Map<*, *>) {
            val pair = mutableListOf<Any?>(k, v)
            out.add(pair)
        }
        return out
    }

    @Suppress("UNCHECKED_CAST")
    fun merge(a: Any?, b: Any?): Any? {
        val m = a as MutableMap<String, Any?>
        for ((k, v) in b as Map<*, *>) m[k.toString()] = v
        return a
    }

    fun fromPairs(pairs: Any?): Any? {
        val out = linkedMapOf<String, Any?>()
        for (p in pairs as List<*>) {
            val kv = p as List<*>
            out[text(kv[0])] = kv[1]
        }
        return out
    }

    fun toPairs(d: Any?): Any? = items(d)

    @Suppress("UNCHECKED_CAST")
    fun reverse(xs: Any?): Any? {
        (xs as MutableList<Any?>).reverse()
        return xs
    }

    fun minOf(xs: Any?): Any? {
        val l = xs as List<*>
        if (l.isEmpty()) throw RuntimeException("min_of() on an empty list")
        var best: Any? = l[0]
        for (item in l) if (compareValues(item, best) < 0) best = item
        return best
    }

    fun maxOf(xs: Any?): Any? {
        val l = xs as List<*>
        if (l.isEmpty()) throw RuntimeException("max_of() on an empty list")
        var best: Any? = l[0]
        for (item in l) if (compareValues(item, best) > 0) best = item
        return best
    }

    fun sum(xs: Any?): Any? {
        var totalDouble = 0.0
        var totalLong = 0L
        var isDouble = false
        for (item in xs as List<*>) {
            if (item is Double) isDouble = true
            totalDouble += num(item)
            totalLong += long(item)
        }
        return if (isDouble) totalDouble else totalLong
    }

    @Suppress("UNCHECKED_CAST")
    fun sort(xs: Any?): Long {
        val l = xs as MutableList<Any?>
        l.sortWith { a, b -> compareValues(a, b) }
        return 1L
    }

    private fun compareValues(a: Any?, b: Any?): Int {
        if (a is Number && b is Number) return num(a).compareTo(num(b))
        return text(a).compareTo(text(b))
    }

    @Suppress("UNCHECKED_CAST")
    fun add(s: Any?, v: Any?): Long {
        (s as MutableSet<Any?>).add(v)
        return 1L
    }

    @Suppress("UNCHECKED_CAST")
    fun discard(s: Any?, v: Any?): Long {
        (s as MutableSet<Any?>).remove(v)
        return 1L
    }

    fun union(a: Any?, b: Any?): LinkedHashSet<Any?> {
        val out = LinkedHashSet<Any?>()
        out.addAll(a as Set<*>)
        out.addAll(b as Set<*>)
        return out
    }

    fun intersect(a: Any?, b: Any?): LinkedHashSet<Any?> {
        val out = LinkedHashSet<Any?>()
        val bs = b as Set<*>
        for (item in a as Set<*>) if (bs.contains(item)) out.add(item)
        return out
    }

    fun diff(a: Any?, b: Any?): LinkedHashSet<Any?> {
        val out = LinkedHashSet<Any?>()
        val bs = b as Set<*>
        for (item in a as Set<*>) if (!bs.contains(item)) out.add(item)
        return out
    }

    fun toList(v: Any?): MutableList<Any?> = when (v) {
        is List<*> -> @Suppress("UNCHECKED_CAST") (v as MutableList<Any?>).toMutableList()
        is Set<*> -> v.toMutableList()
        is Map<*, *> -> items(v)
        is String -> v.map { it.toString() as Any? }.toMutableList()
        else -> mutableListOf(v)
    }

    fun map(xs: Any?, f: (Any?) -> Any?): MutableList<Any?> {
        val out = mutableListOf<Any?>()
        for (item in iter(xs)) out.add(f(item))
        return out
    }

    fun filter(xs: Any?, f: (Any?) -> Any?): MutableList<Any?> {
        val out = mutableListOf<Any?>()
        for (item in iter(xs)) if (truthy(f(item))) out.add(item)
        return out
    }

    fun reduce(xs: Any?, f: (Any?, Any?) -> Any?, init: Any?): Any? {
        var acc = init
        for (item in iter(xs)) acc = f(acc, item)
        return acc
    }

    fun any(xs: Any?, f: (Any?) -> Any?): Boolean {
        for (item in iter(xs)) if (truthy(f(item))) return true
        return false
    }

    fun all(xs: Any?, f: (Any?) -> Any?): Boolean {
        for (item in iter(xs)) if (!truthy(f(item))) return false
        return true
    }

    fun sortBy(xs: Any?, f: (Any?) -> Any?): Long {
        @Suppress("UNCHECKED_CAST")
        (xs as MutableList<Any?>).sortWith { a, b -> compareValues(f(a), f(b)) }
        return 1L
    }

    fun groupBy(xs: Any?, f: (Any?) -> Any?): Any? {
        val out = linkedMapOf<String, Any?>()
        for (item in iter(xs)) {
            val k = text(f(item))
            @Suppress("UNCHECKED_CAST")
            val bucket = out.getOrPut(k) { mutableListOf<Any?>() } as MutableList<Any?>
            bucket.add(item)
        }
        return out
    }

    fun zip(a: Any?, b: Any?): MutableList<Any?> {
        val la = toList(a)
        val lb = toList(b)
        val out = mutableListOf<Any?>()
        val n = minOf(la.size, lb.size)
        for (i in 0 until n) out.add(mutableListOf<Any?>(la[i], lb[i]))
        return out
    }

    fun enumerate(xs: Any?): MutableList<Any?> {
        val out = mutableListOf<Any?>()
        var i = 0L
        for (item in iter(xs)) {
            out.add(mutableListOf<Any?>(i, item))
            i++
        }
        return out
    }

    fun first(v: Any?): Any? = at(v, 0L)
    fun second(v: Any?): Any? {
        if (v is Number) {
            val t = Instant.ofEpochSecond(long(v)).atZone(ZoneId.systemDefault())
            return t.second.toLong()
        }
        return at(v, 1L)
    }
    fun third(v: Any?): Any? = at(v, 2L)

    fun pair(a: Any?, b: Any?): MutableList<Any?> = mutableListOf(a, b)
    fun triple(a: Any?, b: Any?, c: Any?): MutableList<Any?> = mutableListOf(a, b, c)
    fun toTuple(v: Any?): Any? = toList(v)

    // -- text -----------------------------------------------------------
    fun upper(s: Any?): String = text(s).uppercase()
    fun lower(s: Any?): String = text(s).lowercase()
    fun strip(s: Any?): String = text(s).trim()
    fun trimStart(s: Any?): String = text(s).trimStart()
    fun trimEnd(s: Any?): String = text(s).trimEnd()
    fun contains(s: Any?, sub: Any?): Boolean = text(s).contains(text(sub))
    fun startsWith(s: Any?, sub: Any?): Boolean = text(s).startsWith(text(sub))
    fun endsWith(s: Any?, sub: Any?): Boolean = text(s).endsWith(text(sub))
    fun find(s: Any?, sub: Any?): Long = text(s).indexOf(text(sub)).toLong()
    fun lastIndexOf(s: Any?, sub: Any?): Long = text(s).lastIndexOf(text(sub)).toLong()
    fun replace(s: Any?, from: Any?, to: Any?): String = text(s).replace(text(from), text(to))
    fun replaceAll(s: Any?, from: Any?, to: Any?): String = text(s).replace(text(from), text(to))
    fun substr(s: Any?, start: Any?, length: Any?): String {
        val t = text(s)
        val a = long(start).toInt().coerceIn(0, t.length)
        val b = (a + long(length).toInt()).coerceIn(0, t.length)
        return if (b <= a) "" else t.substring(a, b)
    }
    fun charAt(s: Any?, i: Any?): String {
        val t = text(s)
        val idx = long(i).toInt()
        if (idx < 0 || idx >= t.length) throw RuntimeException("char_at() index out of range")
        return t[idx].toString()
    }
    fun lines(s: Any?): MutableList<Any?> = text(s).split("\n").map { it as Any? }.toMutableList()
    fun chars(s: Any?): MutableList<Any?> = text(s).map { it.toString() as Any? }.toMutableList()
    fun padLeft(s: Any?, n: Any?): String = text(s).padStart(long(n).toInt())
    fun padRight(s: Any?, n: Any?): String = text(s).padEnd(long(n).toInt())
    fun countSub(s: Any?, sub: Any?): Long {
        val t = text(s)
        val needle = text(sub)
        if (needle.isEmpty()) return 0L
        var count = 0L
        var idx = t.indexOf(needle)
        while (idx >= 0) { count++; idx = t.indexOf(needle, idx + needle.length) }
        return count
    }
    fun isDigit(s: Any?): Boolean = text(s).all { it.isDigit() } && text(s).isNotEmpty()
    fun isAlpha(s: Any?): Boolean = text(s).all { it.isLetter() } && text(s).isNotEmpty()
    fun isSpace(s: Any?): Boolean = text(s).all { it.isWhitespace() } && text(s).isNotEmpty()
    fun toUpperFirst(s: Any?): String {
        val t = text(s)
        if (t.isEmpty()) return t
        return t[0].uppercaseChar() + t.substring(1)
    }
    fun strRepeat(s: Any?, n: Any?): String = text(s).repeat(long(n).toInt().coerceAtLeast(0))
    fun split(s: Any?, sep: Any?): MutableList<Any?> = text(s).split(text(sep)).map { it as Any? }.toMutableList()
    fun join(xs: Any?, sep: Any?): String = (xs as List<*>).joinToString(text(sep)) { text(it) }
    fun box(v: Any?): Any? = v

    // -- conversions ------------------------------------------------------
    fun toText(v: Any?): String = text(v)
    fun toInt(v: Any?): Long = when (v) {
        is Number -> v.toLong()
        is String -> v.trim().toLongOrNull() ?: throw IllegalStateException("that text is not a whole number, so to_int() cannot use it. Check the text first with is_number(text), and use your own spare value when it is not a number")
        is Boolean -> if (v) 1L else 0L
        else -> 0L
    }
    fun toFloat(v: Any?): Double = num(v)
    fun asText(v: Any?): String = text(v)
    fun asInt(v: Any?): Long = long(v)
    fun asFloat(v: Any?): Double = num(v)
    fun asBool(v: Any?): Boolean = truthy(v)
    fun kindOf(v: Any?): String = when (v) {
        null -> "nothing"
        is Boolean -> "bool"
        is Double -> "float"
        is Number -> "int"
        is String -> "str"
        is List<*> -> "list"
        is Set<*> -> "set"
        is Map<*, *> -> "dict"
        else -> "val"
    }
    fun same(a: Any?, b: Any?): Boolean = eq(a, b)

    // -- formatting -------------------------------------------------------
    private fun groupDigits(intPart: String, indian: Boolean): String {
        if (intPart.length <= 3) return intPart
        if (!indian) {
            val out = StringBuilder()
            var i = intPart.length
            var first = true
            while (i > 0) {
                val start = maxOf(0, i - 3)
                if (!first) out.insert(0, ",")
                out.insert(0, intPart.substring(start, i))
                first = false
                i = start
            }
            return out.toString()
        }
        val last3 = intPart.substring(intPart.length - 3)
        var rest = intPart.substring(0, intPart.length - 3)
        val groups = mutableListOf<String>()
        while (rest.length > 2) {
            groups.add(0, rest.substring(rest.length - 2))
            rest = rest.substring(0, rest.length - 2)
        }
        if (rest.isNotEmpty()) groups.add(0, rest)
        groups.add(last3)
        return groups.joinToString(",")
    }

    fun format(v: Any?, pat: Any?): String {
        val p = text(pat)
        val n = num(v)
        var dec = -1
        val dotAt = p.indexOf(".")
        if (dotAt >= 0) {
            dec = p.substring(dotAt + 1).toIntOrNull() ?: 10
            if (dec > 10) dec = 10
        }
        if (p.contains("percent")) {
            if (dec < 0) dec = 0
            return String.format("%.${dec}f", n * 100) + "%"
        }
        if (p.contains("money") || p.contains("rupees")) {
            val indian = p.contains("rupees")
            val sym = if (indian) "₹" else "$"
            if (dec < 0) dec = 2
            val fixed = String.format("%.${dec}f", kotlin.math.abs(n))
            val parts = fixed.split(".")
            val sign = if (n < 0) "-" else ""
            var out = sign + sym + groupDigits(parts[0], indian)
            if (dec > 0) out += "." + parts[1]
            return out
        }
        if (p.contains("commas")) {
            val parts = text(v).split(".")
            val sign = if (parts[0].startsWith("-")) "-" else ""
            val intPart = parts[0].removePrefix("-")
            var out = sign + groupDigits(intPart, false)
            if (parts.size > 1) out += "." + parts[1]
            return out
        }
        if (p == "date") return Instant.ofEpochSecond(long(v)).atZone(ZoneId.systemDefault()).toLocalDate().toString()
        if (p == "time") return Instant.ofEpochSecond(long(v)).atZone(ZoneId.systemDefault()).toLocalTime().format(DateTimeFormatter.ofPattern("HH:mm:ss"))
        if (p == "datetime") return Instant.ofEpochSecond(long(v)).atZone(ZoneId.systemDefault()).format(DateTimeFormatter.ofPattern("yyyy-MM-dd HH:mm:ss"))
        val m = Regex("^(\\d+) decimals$").matchEntire(p)
        if (m != null) return String.format("%.${m.groupValues[1].toInt()}f", n)
        if (dec >= 0) return String.format("%.${dec}f", n)
        return text(v)
    }

    // -- JSON ---------------------------------------------------------------
    private fun jsonToValue(j: Any?): Any? = when (j) {
        JSONObject.NULL -> null
        is JSONObject -> {
            val out = linkedMapOf<String, Any?>()
            val keys = j.keys()
            while (keys.hasNext()) {
                val k = keys.next()
                out[k] = jsonToValue(j.get(k))
            }
            out
        }
        is JSONArray -> {
            val out = mutableListOf<Any?>()
            for (i in 0 until j.length()) out.add(jsonToValue(j.get(i)))
            out
        }
        is Number -> if (j is Double || j is Float) j.toDouble() else j.toLong()
        is Boolean -> j
        is String -> j
        else -> j.toString()
    }

    fun jsonParse(s: Any?): Any? {
        val t = text(s).trim()
        return try {
            if (t.startsWith("{")) jsonToValue(JSONObject(t)) else if (t.startsWith("[")) jsonToValue(JSONArray(t)) else throw RuntimeException("not JSON")
        } catch (e: Exception) {
            throw RuntimeException("invalid JSON")
        }
    }

    fun jsonText(v: Any?): String = render(v, true)
    fun jsonOk(s: Any?): Boolean = try {
        jsonParse(s)
        true
    } catch (e: Exception) {
        false
    }

    fun jsonPretty(v: Any?): String {
        val t = text(v).trim()
        return try {
            if (t.startsWith("{")) JSONObject(t).toString(2) else if (t.startsWith("[")) JSONArray(t).toString(2) else render(v, true)
        } catch (e: Exception) {
            render(v, true)
        }
    }

    // -- errors, attempts and checks --------------------------------------
    fun fail(msg: Any?): Nothing = throw RuntimeException(text(msg))

    fun attempt(f: () -> Any?): Any? {
        return try {
            val out = linkedMapOf<String, Any?>()
            out["ok"] = true
            out["value"] = f()
            out["error"] = ""
            out
        } catch (e: Exception) {
            val out = linkedMapOf<String, Any?>()
            out["ok"] = false
            out["value"] = null
            out["error"] = e.message ?: "failed"
            out
        }
    }

    private var checks = 0L
    private var failures = 0L

    fun check(cond: Any?, label: Any?): Long {
        if (!truthy(cond)) {
            Log.e("Roy", "FAIL: " + text(label))
            failures++
        } else {
            checks++
        }
        return 1L
    }

    fun assertEq(a: Any?, b: Any?, label: Any?): Long = check(eq(a, b), label)
    fun assertTrue(c: Any?, label: Any?): Long = check(truthy(c), label)
    fun assertThrows(f: () -> Any?, label: Any?): Long {
        return try {
            f()
            check(false, label)
        } catch (e: Exception) {
            check(true, label)
        }
    }

    fun testSummary(): String = "$checks passed, $failures failed"

    // -- time and arguments -----------------------------------------------
    fun now(): Long = System.currentTimeMillis() / 1000L
    fun monotonic(): Double = System.nanoTime() / 1_000_000_000.0
    fun dateToday(): String = LocalDate.now().toString()
    fun iso(t: Any?): String = Instant.ofEpochSecond(long(t)).atZone(ZoneId.systemDefault()).format(DateTimeFormatter.ISO_LOCAL_DATE_TIME)
    fun year(t: Any?): Long = Instant.ofEpochSecond(long(t)).atZone(ZoneId.systemDefault()).year.toLong()
    fun month(t: Any?): Long = Instant.ofEpochSecond(long(t)).atZone(ZoneId.systemDefault()).monthValue.toLong()
    fun day(t: Any?): Long = Instant.ofEpochSecond(long(t)).atZone(ZoneId.systemDefault()).dayOfMonth.toLong()
    fun hour(t: Any?): Long = Instant.ofEpochSecond(long(t)).atZone(ZoneId.systemDefault()).hour.toLong()
    fun minute(t: Any?): Long = Instant.ofEpochSecond(long(t)).atZone(ZoneId.systemDefault()).minute.toLong()
    fun weekday(t: Any?): Long = (Instant.ofEpochSecond(long(t)).atZone(ZoneId.systemDefault()).dayOfWeek.value % 7).toLong()
    fun timeParts(t: Any?): Any? {
        val z = Instant.ofEpochSecond(long(t)).atZone(ZoneId.systemDefault())
        val out = linkedMapOf<String, Any?>()
        out["year"] = z.year.toLong()
        out["month"] = z.monthValue.toLong()
        out["day"] = z.dayOfMonth.toLong()
        out["hour"] = z.hour.toLong()
        out["minute"] = z.minute.toLong()
        out["second"] = z.second.toLong()
        out["weekday"] = (z.dayOfWeek.value % 7).toLong()
        return out
    }
    fun addSeconds(t: Any?, n: Any?): Long = long(t) + long(n)
    fun diffSeconds(a: Any?, b: Any?): Long = long(a) - long(b)
    fun fromIso(s: Any?): Long = Instant.parse(text(s)).epochSecond
    fun formatTime(t: Any?, fmt: Any?): String = Instant.ofEpochSecond(long(t)).atZone(ZoneId.systemDefault()).format(DateTimeFormatter.ofPattern(text(fmt)))
    fun parseTime(s: Any?, fmt: Any?): Long {
        return try {
            LocalDate.parse(text(s), DateTimeFormatter.ofPattern(text(fmt))).atStartOfDay(ZoneId.systemDefault()).toEpochSecond()
        } catch (e: Exception) {
            0L
        }
    }

    // -- random -------------------------------------------------------------
    private var rng = Random(System.nanoTime())
    fun seed(n: Any?): Long {
        rng = Random(long(n))
        return 1L
    }
    fun randFloat(): Double = rng.nextDouble()
    fun randInt(lo: Any?, hi: Any?): Long {
        val a = long(lo)
        val b = long(hi)
        if (b <= a) return a
        return a + rng.nextLong(b - a)
    }
    fun randBool(): Boolean = rng.nextBoolean()
    fun choice(xs: Any?): Any? {
        val l = toList(xs)
        if (l.isEmpty()) throw RuntimeException("choice() on an empty list")
        return l[rng.nextInt(l.size)]
    }
    @Suppress("UNCHECKED_CAST")
    fun shuffle(xs: Any?): Long {
        (xs as MutableList<Any?>).shuffle(rng)
        return 1L
    }
    fun sample(xs: Any?, n: Any?): MutableList<Any?> {
        val l = toList(xs).toMutableList()
        l.shuffle(rng)
        return l.take(long(n).toInt().coerceIn(0, l.size)).toMutableList()
    }
    fun uuid(): String = UUID.randomUUID().toString()

    // -- digests and password hashing -------------------------------------
    // SHA-256, HMAC-SHA256 and PBKDF2-HMAC-SHA256 from the Java standard
    // library. The answers match the C version exactly, including the
    // stored form pbkdf2-sha256$100000$<salt>$<key>. PBKDF2 is built
    // from Mac directly, so it works on every API level the app runs on,
    // not only on API 26 and newer, where the PBKDF2 factory arrived.
    fun sha256Hex(s: Any?): String {
        val digest = java.security.MessageDigest.getInstance("SHA-256")
        return hexEncode(digest.digest(text(s).toByteArray(Charsets.UTF_8)))
    }
    fun hmacSha256Hex(key: Any?, msg: Any?): String {
        return hexEncode(hmacBytes(text(key).toByteArray(Charsets.UTF_8), text(msg).toByteArray(Charsets.UTF_8)))
    }
    fun passwordHash(pw: Any?): String {
        val salt = ByteArray(16)
        java.security.SecureRandom().nextBytes(salt)
        val dk = pbkdf2(text(pw), salt, 100000)
        return "pbkdf2-sha256\$100000\$" + hexEncode(salt) + "\$" + hexEncode(dk)
    }
    fun passwordCheck(pw: Any?, stored: Any?): Boolean {
        val parts = text(stored).split("$")
        if (parts.size != 4 || parts[0] != "pbkdf2-sha256") return false
        val iters = parts[1].toIntOrNull() ?: return false
        if (iters < 1 || iters > 10000000) return false
        if (parts[2].length != 32 || parts[3].length != 64) return false
        val salt = try { hexDecode(parts[2]) } catch (e: Exception) { return false }
        val want = try { hexDecode(parts[3]) } catch (e: Exception) { return false }
        val got = pbkdf2(text(pw), salt, iters)
        return java.security.MessageDigest.isEqual(got, want)
    }

    // -- SHA-512 and Ed25519 -------------------------------------------------
    // SHA-512 and the field arithmetic come from the Java standard library
    // (MessageDigest and BigInteger), so the answers match the C and
    // JavaScript versions exactly. All values cross as lower case hex
    // text, never as raw bytes. A malformed input gives back "" for a
    // text result and false for verify, never a panic.
    fun sha512Hex(s: Any?): String {
        val digest = java.security.MessageDigest.getInstance("SHA-512")
        return hexEncode(digest.digest(text(s).toByteArray(Charsets.UTF_8)))
    }
    fun sha256FileHex(path: Any?): String {
        // The SHA-256 of a file's raw bytes, or "" when it cannot be read.
        return try {
            val digest = java.security.MessageDigest.getInstance("SHA-256")
            hexEncode(digest.digest(java.io.File(text(path)).readBytes()))
        } catch (e: Exception) {
            ""
        }
    }
    private fun edHexDecodeStrict(s: String): ByteArray? {
        if (s.length % 2 != 0 || !s.matches(Regex("[0-9a-fA-F]*"))) return null
        val out = ByteArray(s.length / 2)
        for (i in out.indices) out[i] = s.substring(2 * i, 2 * i + 2).toInt(16).toByte()
        return out
    }
    private fun edLeBytes(n: java.math.BigInteger, len: Int): ByteArray {
        val be = n.toByteArray()
        val stripped = if (be.size > 1 && be[0] == 0.toByte()) be.copyOfRange(1, be.size) else be
        val out = ByteArray(len)
        for (i in stripped.indices) out[i] = stripped[stripped.size - 1 - i]
        return out
    }
    private fun edIntFromLE(b: ByteArray): java.math.BigInteger =
        java.math.BigInteger(1, b.reversedArray())
    private fun edConcat(vararg parts: ByteArray): ByteArray {
        val out = ByteArray(parts.sumOf { it.size })
        var o = 0
        for (p in parts) { p.copyInto(out, o); o += p.size }
        return out
    }
    private fun edSha512(b: ByteArray): ByteArray =
        java.security.MessageDigest.getInstance("SHA-512").digest(b)
    private fun edSha256(b: ByteArray): ByteArray =
        java.security.MessageDigest.getInstance("SHA-256").digest(b)
    // ---- Ed25519, extended coordinates (X:Y:T:Z), a = -1 -------------------
    private val edQ = java.math.BigInteger.ONE.shiftLeft(255)
        .subtract(java.math.BigInteger.valueOf(19))
    private val edL = java.math.BigInteger.ONE.shiftLeft(252)
        .add(java.math.BigInteger("27742317777372353535851937790883648493"))
    private val edD = java.math.BigInteger.valueOf(-121665)
        .multiply(java.math.BigInteger.valueOf(121666).modPow(edQ.subtract(java.math.BigInteger.TWO), edQ)).mod(edQ)
    private val edI = java.math.BigInteger.TWO
        .modPow(edQ.subtract(java.math.BigInteger.ONE).divide(java.math.BigInteger.valueOf(4)), edQ)
    private data class EdPoint(val X: java.math.BigInteger, val Y: java.math.BigInteger,
        val T: java.math.BigInteger, val Z: java.math.BigInteger)
    private fun edXrecover(y: java.math.BigInteger): java.math.BigInteger? {
        val xx = y.multiply(y).subtract(java.math.BigInteger.ONE).multiply(
            edD.multiply(y).multiply(y).add(java.math.BigInteger.ONE)
                .modPow(edQ.subtract(java.math.BigInteger.TWO), edQ)).mod(edQ)
        var x = xx.modPow(edQ.add(java.math.BigInteger.valueOf(3)).divide(java.math.BigInteger.valueOf(8)), edQ)
        if (x.multiply(x).mod(edQ) != xx) x = x.multiply(edI).mod(edQ)
        if (x.multiply(x).mod(edQ) != xx) return null
        if (x.testBit(0)) x = edQ.subtract(x)
        return x
    }
    private val edBy = java.math.BigInteger.valueOf(4)
        .multiply(java.math.BigInteger.valueOf(5).modPow(edQ.subtract(java.math.BigInteger.TWO), edQ)).mod(edQ)
    private val edBx = edXrecover(edBy)!!
    private val edB = EdPoint(edBx, edBy, edBx.multiply(edBy).mod(edQ), java.math.BigInteger.ONE)
    private fun edGeAdd(p: EdPoint, q: EdPoint): EdPoint {
        val A = p.X.multiply(q.X).mod(edQ)
        val Bb = p.Y.multiply(q.Y).mod(edQ)
        val C = p.T.multiply(edD).mod(edQ).multiply(q.T).mod(edQ)
        val Dd = p.Z.multiply(q.Z).mod(edQ)
        val E = p.X.add(p.Y).mod(edQ).multiply(q.X.add(q.Y).mod(edQ)).mod(edQ).subtract(A).subtract(Bb).mod(edQ)
        val F = Dd.subtract(C).mod(edQ)
        val G = Dd.add(C).mod(edQ)
        val H = Bb.add(A).mod(edQ)
        return EdPoint(E.multiply(F).mod(edQ), G.multiply(H).mod(edQ),
            E.multiply(H).mod(edQ), F.multiply(G).mod(edQ))
    }
    private fun edGeDouble(p: EdPoint): EdPoint {
        val A = p.X.multiply(p.X).mod(edQ)
        val Bb = p.Y.multiply(p.Y).mod(edQ)
        val C = java.math.BigInteger.TWO.multiply(p.Z.multiply(p.Z).mod(edQ)).mod(edQ)
        val Dd = edQ.subtract(A).mod(edQ)
        val E = p.X.add(p.Y).mod(edQ).multiply(p.X.add(p.Y).mod(edQ)).mod(edQ).subtract(A).subtract(Bb).mod(edQ)
        val G = Dd.add(Bb).mod(edQ)
        val F = G.subtract(C).mod(edQ)
        val H = Dd.subtract(Bb).mod(edQ)
        return EdPoint(E.multiply(F).mod(edQ), G.multiply(H).mod(edQ),
            E.multiply(H).mod(edQ), F.multiply(G).mod(edQ))
    }
    private fun edGeScalarmult(p: EdPoint, scalar: ByteArray): EdPoint {
        var q = EdPoint(java.math.BigInteger.ZERO, java.math.BigInteger.ONE,
            java.math.BigInteger.ZERO, java.math.BigInteger.ONE)
        for (i in 254 downTo 0) {
            q = edGeDouble(q)
            if ((scalar[i / 8].toInt() shr (i % 8)) and 1 == 1) q = edGeAdd(q, p)
        }
        return q
    }
    private fun edGeAffine(p: EdPoint): Pair<java.math.BigInteger, java.math.BigInteger> {
        val inv = p.Z.modPow(edQ.subtract(java.math.BigInteger.TWO), edQ)
        return Pair(p.X.multiply(inv).mod(edQ), p.Y.multiply(inv).mod(edQ))
    }
    private fun edGeEncode(p: EdPoint): ByteArray {
        val (x, y) = edGeAffine(p)
        val out = edLeBytes(y, 32)
        if (x.testBit(0)) out[31] = (out[31].toInt() or 0x80).toByte()
        return out
    }
    private fun edGeDecode(bytes: ByteArray): EdPoint? {
        val b = bytes.copyOf()
        val sign = (b[31].toInt() shr 7) and 1
        b[31] = (b[31].toInt() and 0x7f).toByte()
        val y = edIntFromLE(b)
        if (y >= edQ) return null
        var x = edXrecover(y) ?: return null
        if ((if (x.testBit(0)) 1 else 0) != sign) x = edQ.subtract(x)
        val lhs = edQ.subtract(x.multiply(x)).add(y.multiply(y)).subtract(java.math.BigInteger.ONE)
            .subtract(edD.multiply(x).multiply(x).multiply(y).multiply(y)).mod(edQ)
        if (lhs != java.math.BigInteger.ZERO) return null
        return EdPoint(x, y, x.multiply(y).mod(edQ), java.math.BigInteger.ONE)
    }
    private fun edClamp(h32: ByteArray): ByteArray {
        val a = h32.copyOf()
        a[0] = (a[0].toInt() and 248).toByte()
        a[31] = (a[31].toInt() and 127).toByte()
        a[31] = (a[31].toInt() or 64).toByte()
        return a
    }
    fun ed25519NewSeed(): String {
        // Fresh operating system entropy, never the seeded generator.
        val b = ByteArray(32)
        java.security.SecureRandom().nextBytes(b)
        return hexEncode(b)
    }
    fun ed25519Publickey(seed: Any?): String {
        val sd = edHexDecodeStrict(text(seed)) ?: return ""
        if (sd.size != 32) return ""
        val h = edSha512(sd)
        val a = edClamp(h.copyOfRange(0, 32))
        return hexEncode(edGeEncode(edGeScalarmult(edB, a)))
    }
    fun ed25519Sign(seed: Any?, msg: Any?): String {
        val sd = edHexDecodeStrict(text(seed)) ?: return ""
        if (sd.size != 32) return ""
        val h = edSha512(sd)
        val a = edClamp(h.copyOfRange(0, 32))
        val pk = edGeEncode(edGeScalarmult(edB, a))
        val mb = text(msg).toByteArray(Charsets.UTF_8)
        val r = edIntFromLE(edSha512(edConcat(h.copyOfRange(32, 64), mb))).mod(edL)
        val renc = edGeEncode(edGeScalarmult(edB, edLeBytes(r, 32)))
        val k = edIntFromLE(edSha512(edConcat(renc, pk, mb))).mod(edL)
        val s = r.add(k.multiply(edIntFromLE(a))).mod(edL)
        return hexEncode(edConcat(renc, edLeBytes(s, 32)))
    }
    fun ed25519Verify(pk: Any?, msg: Any?, sig: Any?): Boolean {
        val pkB = edHexDecodeStrict(text(pk)) ?: return false
        val sigB = edHexDecodeStrict(text(sig)) ?: return false
        if (pkB.size != 32 || sigB.size != 64) return false
        val R = edGeDecode(sigB.copyOfRange(0, 32)) ?: return false
        val A = edGeDecode(pkB) ?: return false
        val s = edIntFromLE(sigB.copyOfRange(32, 64))
        if (s >= edL) return false
        val mb = text(msg).toByteArray(Charsets.UTF_8)
        val k = edIntFromLE(edSha512(edConcat(sigB.copyOfRange(0, 32), pkB, mb))).mod(edL)
        val sb = edGeScalarmult(edB, sigB.copyOfRange(32, 64))
        val ha = edGeScalarmult(A, edLeBytes(k, 32))
        return edGeAffine(sb) == edGeAffine(edGeAdd(R, ha))
    }
    fun ed25519Fingerprint(pk: Any?): String {
        val pkB = edHexDecodeStrict(text(pk)) ?: return ""
        if (pkB.size != 32) return ""
        return hexEncode(edSha256(pkB)).substring(0, 12)
    }

    // -- ChaCha20-Poly1305 encryption --------------------------------------
    // ChaCha20-Poly1305 (RFC 8439) with empty AAD, written in pure Kotlin
    // so it works on every API level, not only on API 28 and newer, where
    // the platform ChaCha20 cipher arrived. The answers match the C and
    // JavaScript versions exactly, including the one line shape
    // chacha20-poly1305$<nonce>$<ciphertext>$<tag>. Poly1305 uses 26 bit
    // limbs, like the C version, so every product fits in a Long.
    private fun le32(b: ByteArray, off: Int): Int {
        return (b[off].toInt() and 0xff) or ((b[off + 1].toInt() and 0xff) shl 8) or
            ((b[off + 2].toInt() and 0xff) shl 16) or ((b[off + 3].toInt() and 0xff) shl 24)
    }
    private fun chachaBlock(key: ByteArray, counter: Int, nonce: ByteArray): ByteArray {
        val st = IntArray(16)
        st[0] = 0x61707865; st[1] = 0x3320646e; st[2] = 0x79622d32; st[3] = 0x6b206574
        for (i in 0 until 8) st[4 + i] = le32(key, i * 4)
        st[12] = counter
        for (i in 0 until 3) st[13 + i] = le32(nonce, i * 4)
        val w = st.copyOf()
        fun qr(a: Int, b: Int, c: Int, d: Int) {
            w[a] = w[a] + w[b]; w[d] = (w[d] xor w[a]).rotateLeft(16)
            w[c] = w[c] + w[d]; w[b] = (w[b] xor w[c]).rotateLeft(12)
            w[a] = w[a] + w[b]; w[d] = (w[d] xor w[a]).rotateLeft(8)
            w[c] = w[c] + w[d]; w[b] = (w[b] xor w[c]).rotateLeft(7)
        }
        repeat(10) {
            qr(0, 4, 8, 12); qr(1, 5, 9, 13); qr(2, 6, 10, 14); qr(3, 7, 11, 15)
            qr(0, 5, 10, 15); qr(1, 6, 11, 12); qr(2, 7, 8, 13); qr(3, 4, 9, 14)
        }
        val out = ByteArray(64)
        for (i in 0 until 16) {
            val v = w[i] + st[i]
            out[i * 4] = v.toByte(); out[i * 4 + 1] = (v shr 8).toByte()
            out[i * 4 + 2] = (v shr 16).toByte(); out[i * 4 + 3] = (v shr 24).toByte()
        }
        return out
    }
    private fun chachaXor(key: ByteArray, nonce: ByteArray, counter: Int, data: ByteArray): ByteArray {
        val out = ByteArray(data.size)
        var off = 0
        var ctr = counter
        while (off < data.size) {
            val block = chachaBlock(key, ctr, nonce)
            ctr += 1
            val n = minOf(64, data.size - off)
            for (i in 0 until n) out[off + i] = (data[off + i].toInt() xor block[i].toInt()).toByte()
            off += n
        }
        return out
    }
    private fun poly1305Mac(key: ByteArray, msg: ByteArray): ByteArray {
        val t0 = le32(key, 0).toLong() and 0xffffffffL
        val t1 = le32(key, 4).toLong() and 0xffffffffL
        val t2 = le32(key, 8).toLong() and 0xffffffffL
        val t3 = le32(key, 12).toLong() and 0xffffffffL
        val r0 = t0 and 0x3ffffffL
        val r1 = ((t0 shr 26) or (t1 shl 6)) and 0x3ffff03L
        val r2 = ((t1 shr 20) or (t2 shl 12)) and 0x3ffc0ffL
        val r3 = ((t2 shr 14) or (t3 shl 18)) and 0x3f03fffL
        val r4 = (t3 shr 8) and 0x00fffffL
        val s1 = r1 * 5; val s2 = r2 * 5; val s3 = r3 * 5; val s4 = r4 * 5
        var h0 = 0L; var h1 = 0L; var h2 = 0L; var h3 = 0L; var h4 = 0L
        var off = 0
        while (off < msg.size) {
            val len = minOf(16, msg.size - off)
            val block = ByteArray(16)
            msg.copyInto(block, 0, off, off + len)
            if (len < 16) block[len] = 1
            val b0 = le32(block, 0).toLong() and 0xffffffffL
            val b1 = le32(block, 4).toLong() and 0xffffffffL
            val b2 = le32(block, 8).toLong() and 0xffffffffL
            val b3 = le32(block, 12).toLong() and 0xffffffffL
            h0 += b0 and 0x3ffffffL
            h1 += ((b0 shr 26) or (b1 shl 6)) and 0x3ffffffL
            h2 += ((b1 shr 20) or (b2 shl 12)) and 0x3ffffffL
            h3 += ((b2 shr 14) or (b3 shl 18)) and 0x3ffffffL
            h4 += (b3 shr 8) and 0x3ffffffL
            if (len == 16) h4 += 1L shl 24
            val d0 = h0 * r0 + h1 * s4 + h2 * s3 + h3 * s2 + h4 * s1
            val d1 = h0 * r1 + h1 * r0 + h2 * s4 + h3 * s3 + h4 * s2
            val d2 = h0 * r2 + h1 * r1 + h2 * r0 + h3 * s4 + h4 * s3
            val d3 = h0 * r3 + h1 * r2 + h2 * r1 + h3 * r0 + h4 * s4
            val d4 = h0 * r4 + h1 * r3 + h2 * r2 + h3 * r1 + h4 * r0
            var c = d0 shr 26; h0 = d0 and 0x3ffffffL
            val e1 = d1 + c; c = e1 shr 26; h1 = e1 and 0x3ffffffL
            val e2 = d2 + c; c = e2 shr 26; h2 = e2 and 0x3ffffffL
            val e3 = d3 + c; c = e3 shr 26; h3 = e3 and 0x3ffffffL
            val e4 = d4 + c; c = e4 shr 26; h4 = e4 and 0x3ffffffL
            h0 += c * 5; c = h0 shr 26; h0 = h0 and 0x3ffffffL; h1 += c
            off += len
        }
        var c = h1 shr 26; h1 = h1 and 0x3ffffffL; h2 += c
        c = h2 shr 26; h2 = h2 and 0x3ffffffL; h3 += c
        c = h3 shr 26; h3 = h3 and 0x3ffffffL; h4 += c
        c = h4 shr 26; h4 = h4 and 0x3ffffffL; h0 += c * 5
        c = h0 shr 26; h0 = h0 and 0x3ffffffL; h1 += c
        val g0v = h0 + 5; c = g0v shr 26; val g0 = g0v and 0x3ffffffL
        val g1v = h1 + c; c = g1v shr 26; val g1 = g1v and 0x3ffffffL
        val g2v = h2 + c; c = g2v shr 26; val g2 = g2v and 0x3ffffffL
        val g3v = h3 + c; c = g3v shr 26; val g3 = g3v and 0x3ffffffL
        val g4 = h4 + c - (1L shl 26)
        val mask = if ((g4 shr 63) != 0L) 0L else -1L
        h0 = (h0 and mask.inv()) or (g0 and mask)
        h1 = (h1 and mask.inv()) or (g1 and mask)
        h2 = (h2 and mask.inv()) or (g2 and mask)
        h3 = (h3 and mask.inv()) or (g3 and mask)
        h4 = (h4 and mask.inv()) or (g4 and mask)
        val w0 = ((h0 or (h1 shl 26)) and 0xffffffffL).toInt()
        val w1 = (((h1 shr 6) or (h2 shl 20)) and 0xffffffffL).toInt()
        val w2 = (((h2 shr 12) or (h3 shl 14)) and 0xffffffffL).toInt()
        val w3 = (((h3 shr 18) or (h4 shl 8)) and 0xffffffffL).toInt()
        val p0 = le32(key, 16); val p1 = le32(key, 20); val p2 = le32(key, 24); val p3 = le32(key, 28)
        var s = (w0.toLong() and 0xffffffffL) + (p0.toLong() and 0xffffffffL)
        val o0 = s.toInt(); var carry = s shr 32
        s = (w1.toLong() and 0xffffffffL) + (p1.toLong() and 0xffffffffL) + carry
        val o1 = s.toInt(); carry = s shr 32
        s = (w2.toLong() and 0xffffffffL) + (p2.toLong() and 0xffffffffL) + carry
        val o2 = s.toInt(); carry = s shr 32
        s = (w3.toLong() and 0xffffffffL) + (p3.toLong() and 0xffffffffL) + carry
        val o3 = s.toInt()
        val out = ByteArray(16)
        for (i in 0 until 4) {
            val w = when (i) { 0 -> o0; 1 -> o1; 2 -> o2; else -> o3 }
            out[i * 4] = w.toByte(); out[i * 4 + 1] = (w shr 8).toByte()
            out[i * 4 + 2] = (w shr 16).toByte(); out[i * 4 + 3] = (w shr 24).toByte()
        }
        return out
    }
    private fun chachaPolyEncrypt(key: ByteArray, nonce: ByteArray, pt: ByteArray): Pair<ByteArray, ByteArray> {
        val block0 = chachaBlock(key, 0, nonce)
        val polyKey = block0.copyOfRange(0, 32)
        val ct = chachaXor(key, nonce, 1, pt)
        val padded = ((ct.size + 15) / 16) * 16
        val msg = ByteArray(padded + 16)
        ct.copyInto(msg)
        var n = ct.size.toLong()
        for (i in 0 until 8) { msg[padded + 8 + i] = (n and 0xff).toByte(); n = n shr 8 }
        return Pair(ct, poly1305Mac(polyKey, msg))
    }
    private fun chachaPolyDecrypt(key: ByteArray, nonce: ByteArray, ct: ByteArray, tag: ByteArray): ByteArray? {
        val block0 = chachaBlock(key, 0, nonce)
        val polyKey = block0.copyOfRange(0, 32)
        val padded = ((ct.size + 15) / 16) * 16
        val msg = ByteArray(padded + 16)
        ct.copyInto(msg)
        var n = ct.size.toLong()
        for (i in 0 until 8) { msg[padded + 8 + i] = (n and 0xff).toByte(); n = n shr 8 }
        val expect = poly1305Mac(polyKey, msg)
        if (!java.security.MessageDigest.isEqual(expect, tag)) return null
        return chachaXor(key, nonce, 1, ct)
    }
    private fun parseHexKey(s: String): ByteArray? {
        if (s.length != 64 || !s.all { it in '0'..'9' || it in 'a'..'f' || it in 'A'..'F' }) return null
        return try { hexDecode(s) } catch (e: Exception) { null }
    }
    fun chachaKey(): String {
        val key = ByteArray(32)
        java.security.SecureRandom().nextBytes(key)
        return hexEncode(key)
    }
    fun chachaEncrypt(keyHex: Any?, text: Any?): String {
        val key = parseHexKey(text(keyHex)) ?: return ""
        val nonce = ByteArray(12)
        java.security.SecureRandom().nextBytes(nonce)
        val pt = text(text).toByteArray(Charsets.UTF_8)
        val (ct, tag) = chachaPolyEncrypt(key, nonce, pt)
        return "chacha20-poly1305$" + hexEncode(nonce) + "$" + hexEncode(ct) + "$" + hexEncode(tag)
    }
    fun chachaDecrypt(keyHex: Any?, data: Any?): String {
        val key = parseHexKey(text(keyHex)) ?: return ""
        val parts = text(data).split("$")
        if (parts.size != 4 || parts[0] != "chacha20-poly1305") return ""
        if (parts[1].length != 24 || parts[3].length != 32 || parts[2].length % 2 != 0) return ""
        if (!parts[1].all { it in '0'..'9' || it in 'a'..'f' || it in 'A'..'F' }) return ""
        if (!parts[2].all { it in '0'..'9' || it in 'a'..'f' || it in 'A'..'F' }) return ""
        if (!parts[3].all { it in '0'..'9' || it in 'a'..'f' || it in 'A'..'F' }) return ""
        val nonce = try { hexDecode(parts[1]) } catch (e: Exception) { return "" }
        val ct = try { hexDecode(parts[2]) } catch (e: Exception) { return "" }
        val tag = try { hexDecode(parts[3]) } catch (e: Exception) { return "" }
        val pt = chachaPolyDecrypt(key, nonce, ct, tag) ?: return ""
        return String(pt, Charsets.UTF_8)
    }
    fun passwordKey(pw: Any?, salt: Any?): String {
        return hexEncode(pbkdf2(text(pw), text(salt).toByteArray(Charsets.UTF_8), 100000))
    }

    // -- a small in-memory store ------------------------------------------
    // store() keeps a value under a name for the life of the program, and
    // recall() reads it back, or nothing when nothing was stored. A ui_
    // app keeps its state here, because a button handler cannot see a
    // top level name.
    private val storeMap = mutableMapOf<String, Any?>()
    fun store(key: Any?, value: Any?): Long {
        storeMap[text(key)] = value
        return 1L
    }
    fun recall(key: Any?): Any? = storeMap[text(key)]

    // -- signed tokens ------------------------------------------------------
    // A token is one line, v1$<seconds>$<subject>$<hmac>, signed with
    // HMAC-SHA256 over "<kind>:<subject>:<seconds>". The kind is "csrf"
    // or "session", so one kind can never be replayed as the other.
    private fun authEscape(s: String): String {
        val out = StringBuilder(s.length * 3)
        for (c in s) {
            if (c == '%') out.append("%25")
            else if (c == '$') out.append("%24")
            else out.append(c)
        }
        return out.toString()
    }
    private fun authUnescape(s: String): String? {
        val out = StringBuilder(s.length)
        var i = 0
        while (i < s.length) {
            if (s[i] == '%') {
                if (i + 2 >= s.length) return null
                if (s[i + 1] == '2' && s[i + 2] == '5') { out.append('%'); i += 3 }
                else if (s[i + 1] == '2' && s[i + 2] == '4') { out.append('$'); i += 3 }
                else return null
            } else {
                out.append(s[i])
                i += 1
            }
        }
        return out.toString()
    }
    private fun authMake(kind: String, secret: Any?, subject: Any?): String {
        val ts = now()
        val mac = hmacSha256Hex(secret, kind + ":" + text(subject) + ":" + ts)
        return "v1$" + ts + "$" + authEscape(text(subject)) + "$" + mac
    }
    private fun authSubject(token: Any?, kind: String, secret: Any?, expect: String, maxAge: Any?): String? {
        val t = text(token)
        val parts = t.split("$")
        if (parts.size != 4 || parts[0] != "v1") return null
        val tsStr = parts[1]
        if (tsStr.isEmpty() || !tsStr.all { it in '0'..'9' }) return null
        val ts = tsStr.toLongOrNull() ?: return null
        if (parts[3].length != 64 || !parts[3].all { it in '0'..'9' || it in 'a'..'f' }) return null
        val age = (maxAge as? Number)?.toLong() ?: text(maxAge).toLongOrNull() ?: return null
        if (age < 0) return null
        val cur = now()
        if (ts > cur || cur - ts > age) return null
        val subject = authUnescape(parts[2]) ?: return null
        if (expect.isNotEmpty() && expect != subject) return null
        val mac = hmacSha256Hex(secret, kind + ":" + subject + ":" + tsStr)
        if (!java.security.MessageDigest.isEqual(mac.toByteArray(Charsets.UTF_8), parts[3].toByteArray(Charsets.UTF_8))) return null
        return subject
    }
    fun csrfToken(secret: Any?, session: Any?): String = authMake("csrf", secret, session)
    fun csrfCheck(token: Any?, secret: Any?, session: Any?, maxAge: Any?): Boolean {
        if (text(session).isEmpty()) return false
        return authSubject(token, "csrf", secret, text(session), maxAge) != null
    }
    fun sessionNew(secret: Any?, user: Any?): String = authMake("session", secret, user)
    fun sessionUser(token: Any?, secret: Any?, maxAge: Any?): String {
        return authSubject(token, "session", secret, "", maxAge) ?: ""
    }
    fun sessionValid(token: Any?, secret: Any?, maxAge: Any?): Boolean {
        return authSubject(token, "session", secret, "", maxAge) != null
    }
    private fun hexEncode(bytes: ByteArray): String {
        val out = StringBuilder(bytes.size * 2)
        for (b in bytes) out.append(String.format("%02x", b.toInt() and 0xff))
        return out.toString()
    }
    private fun hexDecode(hex: String): ByteArray {
        require(hex.length % 2 == 0) { "hex text must have an even length" }
        val out = ByteArray(hex.length / 2)
        for (i in out.indices) out[i] = hex.substring(i * 2, i * 2 + 2).toInt(16).toByte()
        return out
    }
    private fun hmacBytes(keyBytes: ByteArray, msg: ByteArray): ByteArray {
        val mac = javax.crypto.Mac.getInstance("HmacSHA256")
        mac.init(javax.crypto.spec.SecretKeySpec(keyBytes, "HmacSHA256"))
        return mac.doFinal(msg)
    }
    private fun pbkdf2(pw: String, salt: ByteArray, iters: Int): ByteArray {
        val keyBytes = pw.toByteArray(Charsets.UTF_8)
        val msg = salt + byteArrayOf(0, 0, 0, 1)
        var u = hmacBytes(keyBytes, msg)
        val t = u.copyOf()
        for (j in 1 until iters) {
            u = hmacBytes(keyBytes, u)
            for (i in t.indices) t[i] = (t[i].toInt() xor u[i].toInt()).toByte()
        }
        return t
    }

    // -- misc ---------------------------------------------------------------
    fun copy(v: Any?): Any? = when (v) {
        is List<*> -> v.map { copy(it) }.toMutableList()
        is Map<*, *> -> {
            val out = linkedMapOf<String, Any?>()
            for ((k, item) in v) out[k.toString()] = copy(item)
            out
        }
        is Set<*> -> v.map { copy(it) }.toCollection(LinkedHashSet())
        else -> v
    }
    fun memoryUsed(): Long = Runtime.getRuntime().totalMemory() - Runtime.getRuntime().freeMemory()
    fun platform(): String = "android"
    fun envVar(k: Any?): String = System.getenv(text(k)) ?: ""
    fun runCommand(cmd: Any?): Any? {
        // A shell command, run and waited for. Gives back a record
        // with code, out and err, like the C version. Each stream
        // is read on its own thread, so a command that writes a
        // lot to both cannot deadlock.
        return try {
            val proc = ProcessBuilder("/bin/sh", "-c", text(cmd)).start()
            var out = ""
            var err = ""
            val tOut = Thread { out = proc.inputStream.readBytes().toString(Charsets.UTF_8) }
            val tErr = Thread { err = proc.errorStream.readBytes().toString(Charsets.UTF_8) }
            tOut.start()
            tErr.start()
            val code = proc.waitFor()
            tOut.join()
            tErr.join()
            linkedMapOf("code" to code.toLong(), "out" to out, "err" to err)
        } catch (e: Exception) {
            linkedMapOf("code" to -1L, "out" to "", "err" to (e.message ?: "could not run that command"))
        }
    }
    fun sleep(n: Any?): Long {
        Thread.sleep(long(n) * 1000L)
        return 1L
    }
    fun parseInt(s: Any?): Long = toInt(s)
    fun parseFloat(s: Any?): Double = toFloat(s)
    fun isNumber(s: Any?): Boolean = text(s).trim().toDoubleOrNull() != null
    fun urlEncode(s: Any?): String = java.net.URLEncoder.encode(text(s), "UTF-8")
    fun urlDecode(s: Any?): String = java.net.URLDecoder.decode(text(s).replace("+", "%2B"), "UTF-8")
}

// The screen itself. Every ui_ builtin in Roy is a call on this
// object. Views are built as the program runs, on the main thread,
// with plain Android views, no WebView anywhere. Fields are kept by
// name, because a Roy recipe cannot see a top level name: a button
// handler reads the form with ui_value("name"), not with a variable
// it cannot reach.
object RoyUI {
    private var activity: Activity? = null
    private var root: LinearLayout? = null
    private val fields = LinkedHashMap<String, View>()
    private val teal = Color.parseColor("#0F766E")
    private val ink = Color.parseColor("#1F2937")
    private val paper = Color.parseColor("#F7F7F5")

    fun init(a: Activity) {
        activity = a
        val scroll = ScrollView(a)
        val layout = LinearLayout(a)
        layout.orientation = LinearLayout.VERTICAL
        layout.setBackgroundColor(paper)
        val pad = dp(16)
        layout.setPadding(pad, pad, pad, pad)
        scroll.addView(layout, ViewGroup.LayoutParams(ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.WRAP_CONTENT))
        root = layout
        a.setContentView(scroll)
    }

    private fun dp(v: Int): Int {
        val d = activity?.resources?.displayMetrics?.density ?: 1f
        return (v * d).toInt()
    }

    private fun addView(v: View) {
        val params = LinearLayout.LayoutParams(LinearLayout.LayoutParams.MATCH_PARENT, LinearLayout.LayoutParams.WRAP_CONTENT)
        params.bottomMargin = dp(12)
        root?.addView(v, params)
    }

    private fun rounded(color: Int, radiusDp: Int): GradientDrawable {
        val d = GradientDrawable()
        d.setColor(color)
        d.cornerRadius = dp(radiusDp).toFloat()
        return d
    }

    fun screen(title: Any?): Long {
        root?.removeAllViews()
        fields.clear()
        activity?.title = Roy.text(title)
        return 1L
    }

    fun text(s: Any?): Long {
        val tv = TextView(activity)
        tv.text = Roy.text(s)
        tv.textSize = 16f
        tv.setTextColor(ink)
        addView(tv)
        return 1L
    }

    fun heading(s: Any?): Long {
        val tv = TextView(activity)
        tv.text = Roy.text(s)
        tv.textSize = 24f
        tv.setTypeface(Typeface.DEFAULT_BOLD)
        tv.setTextColor(teal)
        addView(tv)
        return 1L
    }

    fun button(label: Any?, onClick: () -> Unit): Long {
        val b = Button(activity)
        b.text = Roy.text(label)
        b.textSize = 16f
        b.setTextColor(Color.WHITE)
        b.background = rounded(teal, 8)
        b.setPadding(dp(16), dp(12), dp(16), dp(12))
        b.setOnClickListener { onClick() }
        addView(b)
        return 1L
    }

    fun input(name: Any?, hint: Any?): Long {
        val et = EditText(activity)
        et.hint = Roy.text(hint)
        et.textSize = 16f
        et.setTextColor(ink)
        et.setHintTextColor(Color.parseColor("#9CA3AF"))
        val bg = rounded(Color.WHITE, 8)
        bg.setStroke(dp(1), Color.parseColor("#D1D5DB"))
        et.background = bg
        et.setPadding(dp(12), dp(12), dp(12), dp(12))
        fields[Roy.text(name)] = et
        addView(et)
        return 1L
    }

    fun choice(name: Any?, items: Any?): Long {
        val sp = Spinner(activity)
        val labels = Roy.toList(items).map { Roy.text(it) }
        val adapter = ArrayAdapter(activity!!, android.R.layout.simple_spinner_item, labels)
        adapter.setDropDownViewResource(android.R.layout.simple_spinner_dropdown_item)
        sp.adapter = adapter
        fields[Roy.text(name)] = sp
        addView(sp)
        return 1L
    }

    fun value(name: Any?): String {
        val v = fields[Roy.text(name)] ?: return ""
        return when (v) {
            is EditText -> v.text.toString()
            is Spinner -> v.selectedItem?.toString() ?: ""
            else -> ""
        }
    }

    fun card(title: Any?, body: Any?, price: Any?): Long {
        val card = LinearLayout(activity)
        card.orientation = LinearLayout.VERTICAL
        card.background = rounded(Color.WHITE, 12)
        card.setPadding(dp(16), dp(16), dp(16), dp(16))
        val t = TextView(activity)
        t.text = Roy.text(title)
        t.textSize = 18f
        t.setTypeface(Typeface.DEFAULT_BOLD)
        t.setTextColor(teal)
        card.addView(t)
        val b = TextView(activity)
        b.text = Roy.text(body)
        b.textSize = 16f
        b.setTextColor(ink)
        val bp = LinearLayout.LayoutParams(LinearLayout.LayoutParams.MATCH_PARENT, LinearLayout.LayoutParams.WRAP_CONTENT)
        bp.topMargin = dp(8)
        card.addView(b, bp)
        val p = TextView(activity)
        p.text = Roy.text(price)
        p.textSize = 16f
        p.setTypeface(Typeface.DEFAULT_BOLD)
        p.setTextColor(teal)
        val pp = LinearLayout.LayoutParams(LinearLayout.LayoutParams.MATCH_PARENT, LinearLayout.LayoutParams.WRAP_CONTENT)
        pp.topMargin = dp(8)
        card.addView(p, pp)
        addView(card)
        return 1L
    }

    fun image(name: Any?): Long {
        val a = activity ?: return 1L
        val resId = a.resources.getIdentifier(Roy.text(name), "drawable", a.packageName)
        if (resId == 0) return 1L
        val iv = ImageView(a)
        iv.setImageResource(resId)
        iv.adjustViewBounds = true
        iv.scaleType = ImageView.ScaleType.FIT_CENTER
        val params = LinearLayout.LayoutParams(LinearLayout.LayoutParams.MATCH_PARENT, LinearLayout.LayoutParams.WRAP_CONTENT)
        params.bottomMargin = dp(12)
        root?.addView(iv, params)
        return 1L
    }

    fun toast(msg: Any?): Long {
        val a = activity ?: return 1L
        Toast.makeText(a, Roy.text(msg), Toast.LENGTH_SHORT).show()
        return 1L
    }

    fun open(url: Any?): Long {
        val a = activity ?: return 1L
        return try {
            val intent = Intent(Intent.ACTION_VIEW, Uri.parse(Roy.text(url)))
            a.startActivity(intent)
            1L
        } catch (e: Exception) {
            toast("No browser found for that link.")
            1L
        }
    }

    fun show(): Long = 1L
}
