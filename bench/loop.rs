fn main() { let mut s: i64 = 0; let mut i: i64 = 0; while i < 30000000 { s = (s * 31 + i) % 1000000007; i += 1; } println!("{}", s); }
