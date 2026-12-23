#![no_main]
use libfuzzer_sys::fuzz_target;

fuzz_target!(|data: &[u8]| {
    if let Ok(text) = std::str::from_utf8(data) {
        if let Ok(transfer) = beonux_ctl::parse_sysupdate_transfer(text) {
            assert!(transfer.instances_max >= 2);
            if transfer.target_type == "partition" {
                assert!(transfer.partition_type.is_some());
            }
        }
    }
});
