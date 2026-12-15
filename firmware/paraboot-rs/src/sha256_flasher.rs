//! Pure-Rust FIPS 180-4 SHA-256 & Atomic Last-LBA1-Commit Block Image Flasher.
//! Writes payload data blocks first, verifies full readback SHA-256, and writes LBA 0 + LBA 1
//! GPT headers LAST so an unexpected power cut during installation cleanly re-enters ParaInstaller.

use crate::crc32::crc32_ieee;
use crate::gpt_boot::{ESP_TYPE_GUID_LE, GPT_SIGNATURE, LBA_SIZE, LINUX_ARM64_ROOT_GUID_LE};

const K256: [u32; 64] = [
    0x428a2f98, 0x71374491, 0xb5c0fbcf, 0xe9b5dba5, 0x3956c25b, 0x59f111f1, 0x923f82a4, 0xab1c5ed5,
    0xd807aa98, 0x12835b01, 0x243185be, 0x550c7dc3, 0x72be5d74, 0x80deb1fe, 0x9bdc06a7, 0xc19bf174,
    0xe49b69c1, 0xefbe4786, 0x0fc19dc6, 0x240ca1cc, 0x2de92c6f, 0x4a7484aa, 0x5cb0a9dc, 0x76f988da,
    0x983e5152, 0xa831c66d, 0xb00327c8, 0xbf597fc7, 0xc6e00bf3, 0xd5a79147, 0x06ca6351, 0x14292967,
    0x27b70a85, 0x2e1b2138, 0x4d2c6dfc, 0x53380d13, 0x650a7354, 0x766a0abb, 0x81c2c92e, 0x92722c85,
    0xa2bfe8a1, 0xa81a664b, 0xc24b8b70, 0xc76c51a3, 0xd192e819, 0xd6990624, 0xf40e3585, 0x106aa070,
    0x19a4c116, 0x1e376c08, 0x2748774c, 0x34b0bcb5, 0x391c0cb3, 0x4ed8aa4a, 0x5b9cca4f, 0x682e6ff3,
    0x748f82ee, 0x78a5636f, 0x84c87814, 0x8cc70208, 0x90befffa, 0xa4506ceb, 0xbef9a3f7, 0xc67178f2,
];

pub struct Sha256 {
    state: [u32; 8],
    buf: [u8; 64],
    buf_len: usize,
    total_bytes: u64,
}

impl Default for Sha256 {
    fn default() -> Self {
        Self::new()
    }
}

impl Sha256 {
    pub fn new() -> Self {
        Self {
            state: [
                0x6a09e667, 0xbb67ae85, 0x3c6ef372, 0xa54ff53a,
                0x510e527f, 0x9b05688c, 0x1f83d9ab, 0x5be0cd19,
            ],
            buf: [0u8; 64],
            buf_len: 0,
            total_bytes: 0,
        }
    }

    fn compress(state: &mut [u32; 8], block: &[u8; 64]) {
        let mut w = [0u32; 64];
        for (i, word) in w.iter_mut().take(16).enumerate() {
            let j = i * 4;
            *word = u32::from_be_bytes([block[j], block[j + 1], block[j + 2], block[j + 3]]);
        }
        for i in 16..64 {
            let s0 = w[i - 15].rotate_right(7) ^ w[i - 15].rotate_right(18) ^ (w[i - 15] >> 3);
            let s1 = w[i - 2].rotate_right(17) ^ w[i - 2].rotate_right(19) ^ (w[i - 2] >> 10);
            w[i] = w[i - 16].wrapping_add(s0).wrapping_add(w[i - 7]).wrapping_add(s1);
        }

        let [mut a, mut b, mut c, mut d, mut e, mut f, mut g, mut h] = *state;
        for i in 0..64 {
            let s1 = e.rotate_right(6) ^ e.rotate_right(11) ^ e.rotate_right(25);
            let ch = (e & f) ^ ((!e) & g);
            let temp1 = h.wrapping_add(s1).wrapping_add(ch).wrapping_add(K256[i]).wrapping_add(w[i]);
            let s0 = a.rotate_right(2) ^ a.rotate_right(13) ^ a.rotate_right(22);
            let maj = (a & b) ^ (a & c) ^ (b & c);
            let temp2 = s0.wrapping_add(maj);

            h = g;
            g = f;
            f = e;
            e = d.wrapping_add(temp1);
            d = c;
            c = b;
            b = a;
            a = temp1.wrapping_add(temp2);
        }

        state[0] = state[0].wrapping_add(a);
        state[1] = state[1].wrapping_add(b);
        state[2] = state[2].wrapping_add(c);
        state[3] = state[3].wrapping_add(d);
        state[4] = state[4].wrapping_add(e);
        state[5] = state[5].wrapping_add(f);
        state[6] = state[6].wrapping_add(g);
        state[7] = state[7].wrapping_add(h);
    }

    pub fn update(&mut self, mut data: &[u8]) {
        self.total_bytes += data.len() as u64;
        if self.buf_len > 0 {
            let take = (64 - self.buf_len).min(data.len());
            self.buf[self.buf_len..self.buf_len + take].copy_from_slice(&data[..take]);
            self.buf_len += take;
            data = &data[take..];
            if self.buf_len == 64 {
                let block = self.buf;
                Self::compress(&mut self.state, &block);
                self.buf_len = 0;
            }
        }
        while data.len() >= 64 {
            let block: &[u8; 64] = data[..64].try_into().unwrap();
            Self::compress(&mut self.state, block);
            data = &data[64..];
        }
        if !data.is_empty() {
            self.buf[..data.len()].copy_from_slice(data);
            self.buf_len = data.len();
        }
    }

    pub fn finalize(mut self) -> [u8; 32] {
        let bit_len = self.total_bytes * 8;
        self.buf[self.buf_len] = 0x80;
        self.buf_len += 1;
        if self.buf_len > 56 {
            self.buf[self.buf_len..64].fill(0);
            let block = self.buf;
            Self::compress(&mut self.state, &block);
            self.buf_len = 0;
        }
        self.buf[self.buf_len..56].fill(0);
        self.buf[56..64].copy_from_slice(&bit_len.to_be_bytes());
        let block = self.buf;
        Self::compress(&mut self.state, &block);

        let mut out = [0u8; 32];
        for (i, word) in self.state.iter().enumerate() {
            out[i * 4..(i + 1) * 4].copy_from_slice(&word.to_be_bytes());
        }
        out
    }
}

pub fn sha256_digest(data: &[u8]) -> [u8; 32] {
    let mut h = Sha256::new();
    h.update(data);
    h.finalize()
}

pub fn hex_encode(bytes: &[u8]) -> String {
    const HEX: &[u8; 16] = b"0123456789abcdef";
    let mut s = String::with_capacity(bytes.len() * 2);
    for &b in bytes {
        s.push(HEX[(b >> 4) as usize] as char);
        s.push(HEX[(b & 0xF) as usize] as char);
    }
    s
}

/// Builds a standards-compliant GPT disk image containing an EFI System Partition (ESP) and
/// an ARM64 Linux Root partition for testing and ParaInstaller atomic provisioning.
pub fn synthesize_bootable_gpt_image(total_lbas: usize, payload_seed: &[u8]) -> Vec<u8> {
    assert!(total_lbas >= 128, "minimum 128 LBAs required for GPT test image");
    let mut disk = vec![0u8; total_lbas * LBA_SIZE];

    // Protective MBR at LBA 0
    disk[446 + 4] = 0xEE; // GPT Protective type
    disk[446 + 8..446 + 12].copy_from_slice(&1u32.to_le_bytes());
    let mbr_sectors = ((total_lbas - 1).min(u32::MAX as usize)) as u32;
    disk[446 + 12..446 + 16].copy_from_slice(&mbr_sectors.to_le_bytes());
    disk[510] = 0x55;
    disk[511] = 0xAA;

    // 4 partition entries (128 bytes each = 1 LBA at LBA 2)
    let num_entries: u32 = 4;
    let entry_size: u32 = 128;
    let first_usable: u64 = 34;
    let last_usable: u64 = (total_lbas - 34) as u64;
    let esp_start: u64 = 34;
    let esp_end: u64 = 65;
    let root_start: u64 = 66;
    let root_end: u64 = last_usable;

    let entries_off = 2 * LBA_SIZE;
    // Entry 0: EFI System Partition
    disk[entries_off..entries_off + 16].copy_from_slice(&ESP_TYPE_GUID_LE);
    disk[entries_off + 16..entries_off + 32].copy_from_slice(&[0x11; 16]);
    disk[entries_off + 32..entries_off + 40].copy_from_slice(&esp_start.to_le_bytes());
    disk[entries_off + 40..entries_off + 48].copy_from_slice(&esp_end.to_le_bytes());

    // Entry 1: ARM64 RootFS Partition
    let e1 = entries_off + 128;
    disk[e1..e1 + 16].copy_from_slice(&LINUX_ARM64_ROOT_GUID_LE);
    disk[e1 + 16..e1 + 32].copy_from_slice(&[0x22; 16]);
    disk[e1 + 32..e1 + 40].copy_from_slice(&root_start.to_le_bytes());
    disk[e1 + 40..e1 + 48].copy_from_slice(&root_end.to_le_bytes());

    let entries_crc = crc32_ieee(&disk[entries_off..entries_off + (num_entries as usize * entry_size as usize)]);

    // GPT Header at LBA 1
    let hdr_off = LBA_SIZE;
    disk[hdr_off..hdr_off + 8].copy_from_slice(GPT_SIGNATURE);
    disk[hdr_off + 8..hdr_off + 12].copy_from_slice(&0x0001_0000u32.to_le_bytes());
    disk[hdr_off + 12..hdr_off + 16].copy_from_slice(&92u32.to_le_bytes());
    disk[hdr_off + 24..hdr_off + 32].copy_from_slice(&1u64.to_le_bytes()); // my_lba
    disk[hdr_off + 32..hdr_off + 40].copy_from_slice(&((total_lbas - 1) as u64).to_le_bytes());
    disk[hdr_off + 40..hdr_off + 48].copy_from_slice(&first_usable.to_le_bytes());
    disk[hdr_off + 48..hdr_off + 56].copy_from_slice(&last_usable.to_le_bytes());
    disk[hdr_off + 56..hdr_off + 72].copy_from_slice(&[0xAB; 16]);
    disk[hdr_off + 72..hdr_off + 80].copy_from_slice(&2u64.to_le_bytes()); // part_entry_lba
    disk[hdr_off + 80..hdr_off + 84].copy_from_slice(&num_entries.to_le_bytes());
    disk[hdr_off + 84..hdr_off + 88].copy_from_slice(&entry_size.to_le_bytes());
    disk[hdr_off + 88..hdr_off + 92].copy_from_slice(&entries_crc.to_le_bytes());

    let hdr_crc = crc32_ieee(&disk[hdr_off..hdr_off + 92]);
    disk[hdr_off + 16..hdr_off + 20].copy_from_slice(&hdr_crc.to_le_bytes());

    // Write deterministic payload inside ESP & RootFS
    let payload_off = (esp_start as usize) * LBA_SIZE;
    let len = payload_seed.len().min(disk.len() - payload_off);
    disk[payload_off..payload_off + len].copy_from_slice(&payload_seed[..len]);
    disk
}

/// Atomic block flasher: wipes old LBA0/LBA1 first, streams 64KB chunks from LBA 2..end,
/// verifies payload digest, and commits LBA 0 + LBA 1 GPT header as the final atomic step.
pub fn atomic_flash_gpt_image(
    source_img: &[u8],
    expected_sha256: &[u8; 32],
    target_block_dev: &mut [u8],
) -> Result<usize, &'static str> {
    if source_img.len() < 4 * LBA_SIZE || (source_img.len() % LBA_SIZE) != 0 {
        return Err("source image must be >= 4 LBAs and 512B-aligned");
    }
    if target_block_dev.len() < source_img.len() {
        return Err("target storage smaller than OS image");
    }
    if &sha256_digest(source_img) != expected_sha256 {
        return Err("pre-flash SHA-256 verification failed");
    }

    // Step 1: Invalidate target LBA 0 + LBA 1 so interrupted writes cannot boot half-flashed rootfs
    target_block_dev[0..2 * LBA_SIZE].fill(0);

    // Step 2: Stream LBA 2..N in 64 KB chunks
    let body_start = 2 * LBA_SIZE;
    let chunk_sz = 64 * 1024;
    let mut offset = body_start;
    while offset < source_img.len() {
        let end = (offset + chunk_sz).min(source_img.len());
        target_block_dev[offset..end].copy_from_slice(&source_img[offset..end]);
        offset = end;
    }

    // Step 3: Commit LBA 0 (Protective MBR) + LBA 1 (GPT Header) last, then full readback SHA-256!
    target_block_dev[0..body_start].copy_from_slice(&source_img[0..body_start]);
    if &sha256_digest(&target_block_dev[..source_img.len()]) != expected_sha256 {
        target_block_dev[0..body_start].fill(0);
        return Err("post-flash readback SHA-256 mismatch");
    }
    Ok(source_img.len())
}
