use std::collections::HashMap;
fn main() { let mut scores: HashMap<String, i64> = HashMap::new(); for i in 0..20000i64 { scores.insert(format!("key{}", i), i); } let mut total = 0i64; for i in 0..20000i64 { total += scores[&format!("key{}", i)]; } println!("{}", total); }
