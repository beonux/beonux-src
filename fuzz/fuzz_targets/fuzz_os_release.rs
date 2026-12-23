#![no_main]
use libfuzzer_sys::fuzz_target;

fuzz_target!(|data: &[u8]| {
    if let Ok(text) = std::str::from_utf8(data) {
        let map = beonux_ctl::parse_os_release(text);
        for key in map.keys() {
            assert!(!key.is_empty());
            assert!(key.bytes().all(|b| b.is_ascii_alphanumeric() || b == b'_'));
        }
    }
});
