//! WebAssembly Playground for the Font-Provided Cell Widths project.
use std::cell::RefCell;
use ttf_parser::{Face, OutlineBuilder, RawFace, Rect, Tag};

const FONT: &[u8] = include_bytes!("../../build/web-fonts/code.ttf");

// The table lives in the same static subset as the glyph outlines.
fn metadata() -> &'static [u8] {
    RawFace::parse(FONT, 0)
        .ok()
        .and_then(|face| face.table(Tag::from_bytes(b"meta")))
        .unwrap_or_default()
}

#[no_mangle]
pub extern "C" fn meta_ptr() -> *const u8 {
    metadata().as_ptr()
}

#[no_mangle]
pub extern "C" fn meta_len() -> usize {
    metadata().len()
}

#[cfg(target_arch = "wasm32")]
#[link(wasm_import_module = "canvas")]
extern "C" {
    fn draw(op: i32, x: f32, y: f32, x1: f32, y1: f32, x2: f32, y2: f32);
}
struct Pen;
impl Pen {
    fn send(op: i32, points: [f32; 6]) {
        #[cfg(target_arch = "wasm32")]
        unsafe {
            draw(
                op, points[0], points[1], points[2], points[3], points[4], points[5],
            );
        }
        #[cfg(not(target_arch = "wasm32"))]
        let _ = (op, points);
    }
}
impl OutlineBuilder for Pen {
    fn move_to(&mut self, x: f32, y: f32) {
        Self::send(0, [x, y, 0., 0., 0., 0.])
    }
    fn line_to(&mut self, x: f32, y: f32) {
        Self::send(1, [x, y, 0., 0., 0., 0.])
    }
    fn quad_to(&mut self, a: f32, b: f32, x: f32, y: f32) {
        Self::send(2, [a, b, x, y, 0., 0.])
    }
    fn curve_to(&mut self, a: f32, b: f32, c: f32, d: f32, x: f32, y: f32) {
        Self::send(3, [a, b, c, d, x, y])
    }
    fn close(&mut self) {
        Self::send(4, [0.; 6])
    }
}

#[derive(Default, Clone, Copy)]
struct Metrics {
    left: i16,
    right: i16,
    top: i16,
    bottom: i16,
    asc: i16,
    desc: i16,
    em: u16,
    advance: u16,
}
thread_local! {
    static INK:RefCell<Metrics>=RefCell::default();
}

#[no_mangle]
pub extern "C" fn code_outline(cp: u32) -> bool {
    trace(cp, Face::parse(FONT, 0).ok())
}

fn trace(cp: u32, face: Option<Face<'static>>) -> bool {
    let Some(face) = face else { return false };
    let Some(id) = char::from_u32(cp).and_then(|c| face.glyph_index(c)) else {
        return false;
    };
    let Some(Rect {
        x_min,
        x_max,
        y_min,
        y_max,
    }) = face.outline_glyph(id, &mut Pen)
    else {
        return false;
    };
    INK.set(Metrics {
        left: x_min,
        right: x_max,
        top: y_max,
        bottom: y_min,
        asc: face.ascender(),
        desc: face.descender(),
        em: face.units_per_em(),
        advance: face.glyph_hor_advance(id).unwrap_or_default(),
    });
    true
}
#[no_mangle]
pub extern "C" fn metric(i: usize) -> i32 {
    INK.with_borrow(|m| match i {
        0 => m.left as i32,
        1 => m.right as i32,
        2 => m.top as i32,
        3 => m.bottom as i32,
        4 => m.asc as i32,
        5 => m.desc as i32,
        7 => m.advance as i32,
        _ => m.em as i32,
    })
}
