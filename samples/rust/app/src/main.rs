use app::{add, longer};

fn main() {
    let first = std::env::args()
        .nth(1)
        .unwrap_or_else(|| "notes".to_string());
    let second = std::env::args()
        .nth(2)
        .unwrap_or_else(|| "a longer note".to_string());
    println!("lengths: {}", add(first.len() as i64, second.len() as i64));
    println!("longer: {}", longer(&first, &second));
}
