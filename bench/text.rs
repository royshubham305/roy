fn main() { let mut story = String::new(); for _ in 0..50000 { story.push_str("x"); } println!("{}", story.len()); }
