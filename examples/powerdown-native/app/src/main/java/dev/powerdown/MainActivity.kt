package dev.powerdown

import android.app.Activity
import android.os.Bundle

class MainActivity : Activity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        RoyUI.init(this)
        b_top()
    }

    fun b_top(): Any? {
        if (Roy.truthy(Roy.eq(Roy.kindOf(Roy.recall("board")), "null"))) {
            b_start_daily()
        } else {
            b_show_game()
        }
        return null
    }

    fun b_pd_new(): Any? {
        return "0000000000000000000000000"
    }

    fun b_pd_lamp(board: Any?, row: Any?, col: Any?): Any? {
        return Roy.eq(Roy.charAt(board, Roy.plus(Roy.times(Roy.minus(row, 1L), 5L), Roy.minus(col, 1L))), "1")
    }

    fun b_pd_flip(board: Any?, row: Any?, col: Any?): Any? {
        var out: Any? = ""
        for (i in Roy.range(0L, 25L, 1L)) {
            var r: Any? = Roy.plus(Roy.idiv(i, 5L), 1L)
            var c: Any? = Roy.plus(Roy.mod(i, 5L), 1L)
            var hit: Any? = (Roy.truthy((Roy.truthy((Roy.truthy((Roy.truthy((Roy.truthy(Roy.eq(r, row)) && Roy.truthy(Roy.eq(c, col)))) || Roy.truthy((Roy.truthy(Roy.eq(r, Roy.minus(row, 1L))) && Roy.truthy(Roy.eq(c, col)))))) || Roy.truthy((Roy.truthy(Roy.eq(r, Roy.plus(row, 1L))) && Roy.truthy(Roy.eq(c, col)))))) || Roy.truthy((Roy.truthy(Roy.eq(r, row)) && Roy.truthy(Roy.eq(c, Roy.minus(col, 1L))))))) || Roy.truthy((Roy.truthy(Roy.eq(r, row)) && Roy.truthy(Roy.eq(c, Roy.plus(col, 1L))))))
            var lit: Any? = Roy.eq(Roy.charAt(board, i), "1")
            if (Roy.truthy(hit)) {
                lit = (!Roy.truthy(lit))
            }
            if (Roy.truthy(lit)) {
                out = Roy.plus(out, "1")
            } else {
                out = Roy.plus(out, "0")
            }
        }
        return out
    }

    fun b_pd_solved(board: Any?): Any? {
        return Roy.eq(board, b_pd_new())
    }

    fun b_pd_count_on(board: Any?): Any? {
        var n: Any? = 0L
        for (i in Roy.range(0L, 25L, 1L)) {
            if (Roy.truthy(Roy.eq(Roy.charAt(board, i), "1"))) {
                n = Roy.plus(n, 1L)
            }
        }
        return n
    }

    fun b_pd_board_text(board: Any?): Any? {
        var out: Any? = ""
        for (r in Roy.range(1L, 6L, 1L)) {
            var line: Any? = ""
            for (c in Roy.range(1L, 6L, 1L)) {
                if (Roy.truthy(b_pd_lamp(board, r, c))) {
                    line = Roy.plus(line, "\ud83d\udfe1")
                } else {
                    line = Roy.plus(line, "\u2b1b")
                }
                if (Roy.truthy(Roy.lt(c, 5L))) {
                    line = Roy.plus(line, " ")
                }
            }
            out = Roy.plus(out, line)
            if (Roy.truthy(Roy.lt(r, 5L))) {
                out = Roy.plus(out, "\n")
            }
        }
        return out
    }

    fun b_pd_share_grid(board: Any?): Any? {
        var out: Any? = ""
        for (r in Roy.range(1L, 6L, 1L)) {
            var line: Any? = ""
            for (c in Roy.range(1L, 6L, 1L)) {
                if (Roy.truthy(b_pd_lamp(board, r, c))) {
                    line = Roy.plus(line, "\ud83d\udfe1")
                } else {
                    line = Roy.plus(line, "\u2b1b")
                }
            }
            out = Roy.plus(out, line)
            if (Roy.truthy(Roy.lt(r, 5L))) {
                out = Roy.plus(out, "\n")
            }
        }
        return out
    }

    fun b_pd_daily_seed(year: Any?, month: Any?, day: Any?): Any? {
        return Roy.plus(Roy.plus(Roy.times(year, 10000L), Roy.times(month, 100L)), day)
    }

    fun b_pd_make_puzzle(seed: Any?, taps: Any?): Any? {
        Roy.seed(seed)
        var board: Any? = b_pd_new()
        for (i in Roy.range(0L, taps, 1L)) {
            var row: Any? = Roy.randInt(1L, 5L)
            var col: Any? = Roy.randInt(1L, 5L)
            board = b_pd_flip(board, row, col)
        }
        var made: Any? = Roy.dict()
        Roy.setAt(made, "board", board)
        Roy.setAt(made, "par", taps)
        return made
    }

    fun b_pd_time_text(seconds: Any?): Any? {
        var m: Any? = Roy.idiv(seconds, 60L)
        var s: Any? = Roy.mod(seconds, 60L)
        if (Roy.truthy(Roy.lt(s, 10L))) {
            return Roy.plus(Roy.plus(Roy.toText(m), ":0"), Roy.toText(s))
        }
        return Roy.plus(Roy.plus(Roy.toText(m), ":"), Roy.toText(s))
    }

    fun b_two_digits(n: Any?): Any? {
        if (Roy.truthy(Roy.lt(n, 10L))) {
            return Roy.plus("0", Roy.toText(n))
        }
        return Roy.toText(n)
    }

    fun b_today_text(): Any? {
        var t: Any? = Roy.timeParts(Roy.now())
        return Roy.plus(Roy.plus(Roy.plus(Roy.plus(Roy.toText(Roy.asInt(Roy.at(t, "year"))), "-"), b_two_digits(Roy.asInt(Roy.at(t, "month")))), "-"), b_two_digits(Roy.asInt(Roy.at(t, "day"))))
    }

    fun b_today_seed(): Any? {
        var t: Any? = Roy.timeParts(Roy.now())
        return b_pd_daily_seed(Roy.asInt(Roy.at(t, "year")), Roy.asInt(Roy.at(t, "month")), Roy.asInt(Roy.at(t, "day")))
    }

    fun b_five(): Any? {
        var xs: Any? = Roy.list()
        Roy.push(xs, "1")
        Roy.push(xs, "2")
        Roy.push(xs, "3")
        Roy.push(xs, "4")
        Roy.push(xs, "5")
        return xs
    }

    fun b_start_daily(): Any? {
        var made: Any? = b_pd_make_puzzle(b_today_seed(), 10L)
        Roy.store("board", Roy.asText(Roy.get(made, "board", "")))
        Roy.store("start", Roy.asText(Roy.get(made, "board", "")))
        Roy.store("par", Roy.asInt(Roy.get(made, "par", 0L)))
        Roy.store("moves", 0L)
        Roy.store("started", Roy.toInt(Roy.now()))
        Roy.store("mode", "daily")
        Roy.store("date", b_today_text())
        b_show_game()
        return null
    }

    fun b_start_practice(): Any? {
        var made: Any? = b_pd_make_puzzle(Roy.toInt(Roy.now()), 10L)
        Roy.store("board", Roy.asText(Roy.get(made, "board", "")))
        Roy.store("start", Roy.asText(Roy.get(made, "board", "")))
        Roy.store("par", Roy.asInt(Roy.get(made, "par", 0L)))
        Roy.store("moves", 0L)
        Roy.store("started", Roy.toInt(Roy.now()))
        Roy.store("mode", "practice")
        Roy.store("date", "Practice")
        b_show_game()
        return null
    }

    fun b_show_game(): Any? {
        var board: Any? = Roy.asText(Roy.recall("board"))
        var moves: Any? = Roy.asInt(Roy.recall("moves"))
        var par: Any? = Roy.asInt(Roy.recall("par"))
        var date: Any? = Roy.asText(Roy.recall("date"))
        RoyUI.screen("Power Down")
        RoyUI.heading("Power Down")
        RoyUI.text("Tap a lamp to flip it and its neighbours. Turn every lamp off.")
        RoyUI.text(b_pd_board_text(board))
        RoyUI.text(Roy.plus(Roy.plus(Roy.plus(Roy.plus(Roy.plus(Roy.plus(Roy.toText(b_pd_count_on(board)), " lamps lit, "), Roy.toText(moves)), " moves, par "), Roy.toText(par)), "  \u00b7  "), date))
        RoyUI.choice("row", b_five())
        RoyUI.choice("col", b_five())
        RoyUI.button("Flip lamp", { b_flip_lamp() })
        RoyUI.button("Restart puzzle", { b_restart_puzzle() })
        RoyUI.button("Practice", { b_start_practice() })
        RoyUI.show()
        return null
    }

    fun b_flip_lamp(): Any? {
        var r: Any? = RoyUI.value("row")
        var c: Any? = RoyUI.value("col")
        if (Roy.truthy(Roy.eq(Roy.len(r), 0L))) {
            r = "1"
        }
        if (Roy.truthy(Roy.eq(Roy.len(c), 0L))) {
            c = "1"
        }
        var board: Any? = b_pd_flip(Roy.asText(Roy.recall("board")), Roy.toInt(r), Roy.toInt(c))
        Roy.store("board", board)
        Roy.store("moves", Roy.plus(Roy.asInt(Roy.recall("moves")), 1L))
        if (Roy.truthy(b_pd_solved(board))) {
            b_show_win()
        } else {
            b_show_game()
        }
        return null
    }

    fun b_restart_puzzle(): Any? {
        Roy.store("board", Roy.asText(Roy.recall("start")))
        Roy.store("moves", 0L)
        Roy.store("started", Roy.toInt(Roy.now()))
        b_show_game()
        return null
    }

    fun b_show_win(): Any? {
        var moves: Any? = Roy.asInt(Roy.recall("moves"))
        var par: Any? = Roy.asInt(Roy.recall("par"))
        var date: Any? = Roy.asText(Roy.recall("date"))
        var mode: Any? = Roy.asText(Roy.recall("mode"))
        var start: Any? = Roy.asText(Roy.recall("start"))
        var spent: Any? = Roy.minus(Roy.toInt(Roy.now()), Roy.asInt(Roy.recall("started")))
        RoyUI.screen("All lamps off!")
        RoyUI.heading("All lamps off!")
        RoyUI.text(Roy.plus("Power Down  \u00b7  ", date))
        RoyUI.text(b_pd_share_grid(start))
        RoyUI.text(Roy.plus(Roy.plus(Roy.plus(Roy.plus(Roy.toText(moves), " moves, par "), Roy.toText(par)), ", "), b_pd_time_text(spent)))
        if (Roy.truthy(Roy.eq(mode, "daily"))) {
            RoyUI.text("Come back tomorrow for a new puzzle.")
            RoyUI.button("Play again", { b_start_daily() })
        } else {
            RoyUI.text("That was a practice puzzle.")
            RoyUI.button("Play again", { b_start_practice() })
        }
        RoyUI.button("Practice", { b_start_practice() })
        RoyUI.show()
        return null
    }
}
