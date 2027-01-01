//! Small helpers the sample app uses.

/// Adds two numbers, wrapping on overflow.
pub fn add(left: i64, right: i64) -> i64 {
    left.wrapping_add(right)
}

/// Returns the longer of two pieces of text, or the first one when they are the same length.
pub fn longer<'a>(first: &'a str, second: &'a str) -> &'a str {
    if second.len() > first.len() {
        second
    } else {
        first
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn adds_two_numbers() {
        assert_eq!(add(2, 3), 5);
        assert_eq!(add(-2, 2), 0);
    }

    #[test]
    fn picks_the_longer_text() {
        assert_eq!(longer("notes", "a longer note"), "a longer note");
        assert_eq!(longer("tie", "one"), "tie");
    }
}
