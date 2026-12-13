#!/usr/bin/env python3
"""
AltarVision Friendly Fonts — Unicode Telugu OpenType Font Builder

Recreates legacy AnuFonts/*.TTF files into true Unicode Telugu OpenType (.ttf)
fonts with full GSUB shaping (tel2/telu/DFLT) so users can install them and
type Telugu directly from any Telugu keyboard in Photoshop, Premiere Pro, Word,
CorelDRAW, browsers, and mobile apps.
"""

import concurrent.futures
import glob
import json
import os
import re
import sys
import time
from fontTools.feaLib.builder import addOpenTypeFeaturesFromString
from fontTools.misc.timeTools import timestampNow
from fontTools.ttLib import TTFont
from fontTools.ttLib.tables._c_m_a_p import CmapSubtable
from fontTools.ttLib.tables._g_l_y_f import Glyph
from fontTools.ttLib.tables._n_a_m_e import NameRecord

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ANU_DIR = os.path.join(ROOT_DIR, "AnuFonts")
OUT_DIR = os.path.join(ROOT_DIR, "web", "fonts")
HTML_PATH = os.path.join(ROOT_DIR, "web", "index.html")

CP1252_EXTRA_BYTES = {
    0x80: 0x20AC, 0x82: 0x201A, 0x83: 0x0192, 0x84: 0x201E,
    0x85: 0x2026, 0x86: 0x2020, 0x87: 0x2021, 0x88: 0x02C6,
    0x89: 0x2030, 0x8A: 0x0160, 0x8B: 0x2039, 0x8C: 0x0152,
    0x8E: 0x017D, 0x91: 0x2018, 0x92: 0x2019, 0x93: 0x201C,
    0x94: 0x201D, 0x95: 0x2022, 0x96: 0x2013, 0x97: 0x2014,
    0x98: 0x02DC, 0x99: 0x2122, 0x9A: 0x0161, 0x9B: 0x203A,
    0x9C: 0x0153, 0x9E: 0x017E, 0x9F: 0x0178,
}
UNICODE_TO_CP1252 = {cp: b for b, cp in CP1252_EXTRA_BYTES.items()}

TELUGU_CONSONANTS = sorted([
    'క','ఖ','గ','ఘ','ఙ','చ','ఛ','జ','ఝ','ఞ',
    'ట','ఠ','డ','ఢ','ణ','త','థ','ద','ధ','న',
    'ప','ఫ','బ','భ','మ','య','ర','ఱ','ల','ళ',
    'వ','శ','ష','స','హ'
])
TELUGU_MATRAS = ['ా','ి','ీ','ు','ూ','ృ','ౄ','ె','ే','ై','ొ','ో','ౌ','్']
TELUGU_MATRAS_SET = set(TELUGU_MATRAS)
UNDER_BASE_VATTUS = {
    '్ఖ', '్గ', '్ఘ', '్జ', '్ట', '్ఠ', '్డ', '్ణ',
    '్త', '్థ', '్ద', '్ధ', '్ల', '్హ', '్ఱ'
}
RU_8F_BASES = {'క', 'గ', 'ళ', 'క్ష', 'ఱ'}
TRAILING_STEMS = {
    '±', '²', '\u0090', '‘', '„', 'Í', 'ä', '=', 'Ã', '¤',
    'Ë', 'õ', 'þ', 'š', 'ê', '…', 'å', 'T', 'Ö', '”', 'L'
}


def load_anu7():
    with open(HTML_PATH, "r", encoding="utf-8") as f:
        html = f.read()
    m = re.search(r"const ANU_TABLES = (\{.*?\});", html)
    if not m:
        raise RuntimeError("Could not find ANU_TABLES in web/index.html")
    return json.loads(m.group(1))["anu7"]


ANU7 = load_anu7()


def str_to_bytes(s):
    return [UNICODE_TO_CP1252.get(ord(ch), ord(ch)) for ch in s]


TRAILING_STEM_BYTES = {str_to_bytes(s)[0] for s in TRAILING_STEMS}


def space_camel(name):
    spaced = re.sub(r"([a-z])([A-Z])", r"\1 \2", name).strip()
    return re.sub(r"\s+", " ", spaced)


def set_clean_names(tt, family_display, ps_name):
    tbl = tt["name"]
    tbl.names = []
    entries = {
        0: "Built by AltarVision • Developed by Suvarna Raju Arjilli (Unicode Telugu OpenType)",
        1: family_display,
        2: "Regular",
        3: f"2.000;ALTV;{ps_name}",
        4: family_display,
        5: "Version 2.000",
        6: ps_name,
        8: "AltarVision",
        9: "Suvarna Raju Arjilli",
        10: "AltarVision Friendly Fonts — Direct Unicode Telugu OpenType Recreation",
        11: "https://github.com/suvarnatimes/unicodeconverter",
    }
    for nid, text in entries.items():
        # Windows Unicode BMP English US
        rec_win = NameRecord()
        rec_win.nameID = nid
        rec_win.platformID = 3
        rec_win.platEncID = 1
        rec_win.langID = 0x0409
        rec_win.string = text
        tbl.names.append(rec_win)
        # Mac Roman English
        rec_mac = NameRecord()
        rec_mac.nameID = nid
        rec_mac.platformID = 1
        rec_mac.platEncID = 0
        rec_mac.langID = 0
        rec_mac.string = text.encode("ascii", errors="replace").decode("ascii")
        tbl.names.append(rec_mac)


def normalize_metadata(tt, family_display, ps_name, is_telugu=True):
    now = timestampNow()
    tt["head"].created = now
    tt["head"].modified = now
    tt["head"].fontRevision = 2.0

    os2 = tt["OS/2"]
    if os2.version < 4:
        os2.version = 4
        os2.sxHeight = int(tt["hhea"].ascent * 0.5)
        os2.sCapHeight = int(tt["hhea"].ascent * 0.7)
        os2.usDefaultChar = 0
        os2.usBreakChar = 32
        os2.usMaxContext = 6
    os2.ulUnicodeRange1 = 1  # Basic Latin
    os2.ulUnicodeRange2 = 1 << 28  # PUA
    os2.ulUnicodeRange3 = (1 << 7) if is_telugu else 0  # Telugu bit 71
    os2.ulUnicodeRange4 = 0
    os2.ulCodePageRange1 = 1  # Latin 1 (non-Symbol)
    os2.ulCodePageRange2 = 0
    os2.panose.bFamilyType = 2 if is_telugu else 5
    os2.fsType = 0  # Installable embedding allowed

    set_clean_names(tt, family_display, ps_name)


def detect_is_rtl(tt):
    cmap30 = tt["cmap"].getcmap(3, 0).cmap
    glyf = tt["glyf"]
    g_ra = cmap30.get(0xF0E7)
    if not g_ra:
        return False
    gl = glyf[g_ra]
    xmin = getattr(gl, "xMin", 0)
    xmax = getattr(gl, "xMax", 0)
    return xmin < -150 and abs(xmin) > xmax


def build_telugu_font(src_path, out_path, family_display, ps_name):
    tt = TTFont(src_path)
    is_rtl = detect_is_rtl(tt)
    cmap30 = tt["cmap"].getcmap(3, 0).cmap
    glyf = tt["glyf"]
    hmtx = tt["hmtx"].metrics
    old_order = tt.getGlyphOrder()

    byte_to_gname = {b: cmap30[0xF000 + b] for b in range(0x20, 0x100)}
    def bg(b):
        return byte_to_gname[b]
    def seq_g(s):
        return [bg(b) for b in str_to_bytes(s)]
    def ug(ch):
        return f"uni{ord(ch):04X}"

    u_chars = {cp: f"uni{cp:04X}" for cp in range(0x0C00, 0x0C80)}
    for cp in [0x0964, 0x0965, 0x200C, 0x200D, 0x2018, 0x2019, 0x201C, 0x201D, 0x2013, 0x2014]:
        u_chars[cp] = f"uni{cp:04X}"

    existing_set = set(old_order)
    new_glyphs = []
    for cp, gn in u_chars.items():
        if gn not in existing_set:
            new_glyphs.append(gn)
            existing_set.add(gn)

    inter_glyphs = []
    def add_inter(name):
        if name not in existing_set:
            existing_set.add(name)
            inter_glyphs.append(name)
        return name

    VATTU_CONS = [c for c in TELUGU_CONSONANTS if ("్" + c) in ANU7["vattu"]]

    g_k_ssa = add_inter("g_k_ssa")
    g_m_ai = add_inter("g_m_ai")
    v_glyphs = {c: add_inter(f"v_u{ord(c):04X}") for c in VATTU_CONS}
    g_v_ra_81 = add_inter("v_ra_81")
    g_v_ra_E7 = add_inter("v_ra_E7")
    g_v_kshma = add_inter("v_kshma")
    g_v_nya_post = add_inter("v_nya_post")
    g_v_ssa_under = add_inter("v_ssa_under")

    syl_defs = []
    syl_map = {}

    def register_syl(tag, out_str, matra):
        bs = str_to_bytes(out_str)
        eligible = False
        if len(bs) >= 2:
            lc_byte = bs[-1]
            if matra in ("ు", "ూ"):
                eligible = lc_byte in set(str_to_bytes("TÖ”L"))
            elif matra not in ("ు", "ూ", "ె", "ే", "ై"):
                eligible = lc_byte in TRAILING_STEM_BYTES
        gname = add_inter(f"syl_{tag}")
        syl_defs.append((gname, [bg(b) for b in bs], eligible, bs[-1] if eligible else None))
        return gname

    g_kh_pollu_v = register_syl("kh_pollu_v", "UÙ", "్")
    g_sh_pollu_v = register_syl("sh_pollu_v", "XÙ", "్")
    g_kshma_ai = register_syl("kshma_ai", "Â¿ëí", "ై")

    kshma_m_inter = {}
    for m_idx, matra in enumerate([""] + TELUGU_MATRAS):
        if matra == "ై":
            continue
        kshma_m_inter[matra] = add_inter(f"kshma_m{m_idx}")

    for m_idx, matra in enumerate([""] + TELUGU_MATRAS):
        key = "క్ష" + matra
        if matra == "ృ":
            out_s = ANU7["syllables"]["క్ష"] + "\u008f"
        elif matra == "ౄ":
            out_s = ANU7["syllables"]["క్ష"] + "\u008f²"
        elif key in ANU7["syllables"]:
            out_s = ANU7["syllables"][key]
        else:
            continue
        syl_map[("క్ష", matra)] = register_syl(f"ksha_m{m_idx}", out_s, matra)

    for c_idx, c in enumerate(TELUGU_CONSONANTS):
        for m_idx, matra in enumerate([""] + TELUGU_MATRAS):
            if matra == "ృ":
                out_s = ANU7["syllables"][c] + ("\u008f" if c in RU_8F_BASES else "\u007f")
            elif matra == "ౄ":
                out_s = ANU7["syllables"][c] + "\u008f²"
            elif (c + matra) in ANU7["syllables"]:
                out_s = ANU7["syllables"][c + matra]
            elif c in ("ఙ", "ఞ") and matra:
                continue
            else:
                out_s = ANU7["syllables"][c] + ANU7["letters"].get(matra, "")
            syl_map[(c, matra)] = register_syl(f"c{c_idx}_m{m_idx}", out_s, matra)

    under_base_cons = [c for c in VATTU_CONS if ("్" + c) in UNDER_BASE_VATTUS]
    under_base_vnames = [v_glyphs[c] for c in under_base_cons]
    under_v_list = under_base_vnames + [v_glyphs["ఞ"], g_v_ssa_under]
    post_v_list = [v_glyphs[c] for c in VATTU_CONS if ("్" + c) not in UNDER_BASE_VATTUS and c not in ("ర", "ఞ")] + [g_v_nya_post]

    eligible_stem_bytes = sorted({sb for _, _, elig, sb in syl_defs if elig})
    elig_stem_tags = {b: add_inter(f"estem_{b:02X}") for b in eligible_stem_bytes}
    estem_tha_o = add_inter("estem_tha_o")
    estem_tha_au = add_inter("estem_tha_au")

    swap_stem_map = {}
    for b, estem in elig_stem_tags.items():
        for uv in under_v_list:
            swap_stem_map[(estem, uv)] = add_inter(f"sw_{estem}_{uv}")

    tha_swap_map = {}
    for estem in (estem_tha_o, estem_tha_au):
        for v in (under_v_list + post_v_list):
            tha_swap_map[(estem, v)] = add_inter(f"sw_{estem}_{v}")

    swap_post_map = {}
    for pv in post_v_list:
        for uv in under_v_list:
            swap_post_map[(pv, uv)] = add_inter(f"swp_{pv}_{uv}")

    all_new = new_glyphs + inter_glyphs
    for gn in all_new:
        if gn not in glyf:
            glyf[gn] = Glyph()
        if gn not in hmtx:
            hmtx[gn] = (0, 0)
    full_order = old_order + [g for g in all_new if g not in set(old_order)]
    tt.setGlyphOrder(full_order)
    glyf.glyphOrder = full_order

    # Clean Unicode + PUA cmap
    new_cmap_dict = {}
    for d in range(10):
        new_cmap_dict[0x0030 + d] = bg(0x30 + d)
        new_cmap_dict[0x0C66 + d] = bg(0x30 + d)
    punct_map = {
        0x0020: 0x20, 0x00A0: 0x20,
        0x0021: 0x21, 0x0025: 0x25, 0x0026: 0xCA,
        0x0028: 0x28, 0x0029: 0x29, 0x002B: 0x47,
        0x002C: 0x2C, 0x002D: 0x60, 0x002E: 0x2E,
        0x002F: 0x2F, 0x003A: 0x3A, 0x003B: 0xD1,
        0x003D: 0x52, 0x003F: 0x3F,
        0x2013: 0x60, 0x2014: 0x60,
        0x2018: 0xBB, 0x2019: 0xB5,
        0x0964: 0xF6,
    }
    for cp, b in punct_map.items():
        new_cmap_dict[cp] = bg(b)
    for b in range(0x20, 0x100):
        new_cmap_dict[0xF000 + b] = bg(b)
    for cp in range(0x0C00, 0x0C80):
        if cp not in new_cmap_dict:
            new_cmap_dict[cp] = u_chars[cp]
    new_cmap_dict[0x0965] = u_chars[0x0965]
    new_cmap_dict[0x200C] = u_chars[0x200C]
    new_cmap_dict[0x200D] = u_chars[0x200D]

    sub31 = CmapSubtable.newSubtable(4)
    sub31.platformID, sub31.platEncID, sub31.language = 3, 1, 0
    sub31.cmap = dict(new_cmap_dict)

    sub03 = CmapSubtable.newSubtable(4)
    sub03.platformID, sub03.platEncID, sub03.language = 0, 3, 0
    sub03.cmap = dict(new_cmap_dict)

    tt["cmap"].tables = [sub03, sub31]

    # Build FEA rules
    lines = [
        "languagesystem DFLT dflt;",
        "languagesystem tel2 dflt;",
        "languagesystem telu dflt;",
        f"feature akhn {{\n  sub {ug('క')} {ug('్')} {ug('ష')} by {g_k_ssa};\n}} akhn;",
    ]
    if not is_rtl:
        lines.append(f"feature pref {{\n  sub {ug('్')} {ug('ర')} by {v_glyphs['ర']};\n}} pref;")

    lines.append("feature blwf {")
    for c in VATTU_CONS:
        if not is_rtl and c == "ర":
            continue
        lines.append(f"  sub {ug('్')} {ug(c)} by {v_glyphs[c]};")
    lines.append("} blwf;")

    lines.append(f"lookup L_merge_ai_lig {{\n  sub {ug('ె')} {ug('ౖ')} by {g_m_ai};\n}} L_merge_ai_lig;")
    lines.append(f"lookup L_merge_ai_s {{\n  sub {ug('ై')} by {g_m_ai};\n}} L_merge_ai_s;")

    lines.append("lookup L_special_lig {")
    if not is_rtl:
        lines.append(f"  sub {v_glyphs['ర']} {ug('శ')} {ug('ీ')} by {bg(0x6C)};")
    else:
        lines.append(f"  sub {ug('శ')} {ug('ీ')} {v_glyphs['ర']} by {bg(0x6C)};")
    lines.append(f"  sub {ug('క')} {g_m_ai} {v_glyphs['ష']} {v_glyphs['మ']} by {g_kshma_ai};")
    lines.append(f"  sub {g_k_ssa} {v_glyphs['మ']} by {kshma_m_inter['']};")
    for matra in TELUGU_MATRAS:
        if matra == "ై":
            continue
        if ("క", matra) in syl_map:
            lines.append(f"  sub {ug('క')} {ug(matra)} {v_glyphs['ష']} {v_glyphs['మ']} by {kshma_m_inter[matra]};")
    for matra in TELUGU_MATRAS:
        if ("క్ష", matra) in syl_map:
            mg = g_m_ai if matra == "ై" else ug(matra)
            lines.append(f"  sub {ug('క')} {mg} {v_glyphs['ష']} by {syl_map[('క్ష', matra)]};")
    lines.append("} L_special_lig;")

    all_v_names = " ".join([v_glyphs[c] for c in VATTU_CONS])
    lines.append(f"@ALL_V = [{all_v_names}];")
    lines.append(f"@MATRA_OPT = [{' '.join([ug(m) for m in TELUGU_MATRAS if m != 'ై'])} {g_m_ai}];")
    ksha_syls = [g_k_ssa] + [syl_map[("క్ష", m)] for m in [""] + TELUGU_MATRAS if ("క్ష", m) in syl_map]
    lines.append(f"@KSHA_ALL = [{' '.join(ksha_syls)}];")

    lines.append("lookup L_ctx_vattu {")
    lines.append(f"  sub {ug('త')} @MATRA_OPT {v_glyphs['ష']}' by {g_v_ssa_under};")
    lines.append(f"  sub {ug('త')} {v_glyphs['ష']}' by {g_v_ssa_under};")
    lines.append(f"  @NYA_POST_BASE = [{ug('ఘ')} {ug('థ')} {ug('ధ')} {ug('భ')}];")
    lines.append(f"  sub @NYA_POST_BASE @MATRA_OPT {v_glyphs['ఞ']}' by {g_v_nya_post};")
    lines.append(f"  sub @NYA_POST_BASE {v_glyphs['ఞ']}' by {g_v_nya_post};")
    lines.append(f"  sub @KSHA_ALL {v_glyphs['మ']}' by {g_v_kshma};")
    lines.append("} L_ctx_vattu;")

    lines.append(f"@UNDER_V_ALL = [{' '.join(under_v_list)}];")
    lines.append(f"@CONS_ALL = [{' '.join([ug(c) for c in TELUGU_CONSONANTS])} {g_k_ssa}];")
    lines.append("lookup L_ra_variant_ctx {")
    if not is_rtl:
        lines.append(f"  sub {v_glyphs['ర']}' @CONS_ALL {g_m_ai} by {g_v_ra_81};")
        lines.append(f"  sub {v_glyphs['ర']}' @CONS_ALL @UNDER_V_ALL by {g_v_ra_81};")
        lines.append(f"  sub {v_glyphs['ర']}' @CONS_ALL @MATRA_OPT @UNDER_V_ALL by {g_v_ra_81};")
        lines.append(f"  sub {v_glyphs['ర']}' @CONS_ALL @ALL_V @UNDER_V_ALL by {g_v_ra_81};")
        lines.append(f"  sub {v_glyphs['ర']}' @CONS_ALL @MATRA_OPT @ALL_V @UNDER_V_ALL by {g_v_ra_81};")
    else:
        lines.append(f"  sub @CONS_ALL {g_m_ai} {v_glyphs['ర']}' by {g_v_ra_81};")
        lines.append(f"  sub @CONS_ALL {g_m_ai} @ALL_V {v_glyphs['ర']}' by {g_v_ra_81};")
        lines.append(f"  sub @UNDER_V_ALL {v_glyphs['ర']}' by {g_v_ra_81};")
        lines.append(f"  sub @UNDER_V_ALL @ALL_V {v_glyphs['ర']}' by {g_v_ra_81};")
    lines.append("} L_ra_variant_ctx;")
    lines.append(f"lookup L_ra_variant_def {{\n  sub {v_glyphs['ర']} by {g_v_ra_E7};\n}} L_ra_variant_def;")

    lines.append("lookup L_syl_lig {")
    lines.append(f"  sub {g_k_ssa} {ug('్')} by {syl_map[('క్ష', '్')]};")
    for c in TELUGU_CONSONANTS:
        for matra in TELUGU_MATRAS:
            if (c, matra) in syl_map:
                mg = g_m_ai if matra == "ై" else ug(matra)
                lines.append(f"  sub {ug(c)} {mg} by {syl_map[(c, matra)]};")
    lines.append("} L_syl_lig;")

    lines.append("lookup L_syl_single {")
    lines.append(f"  sub {g_k_ssa} by {syl_map[('క్ష', '')]};")
    for c in TELUGU_CONSONANTS:
        lines.append(f"  sub {ug(c)} by {syl_map[(c, '')]};")
    lines.append("} L_syl_single;")

    lines.append("lookup L_expand_kshma {")
    for matra, km in kshma_m_inter.items():
        if ("క", matra) in syl_map:
            lines.append(f"  sub {km} by {syl_map[('క', matra)]} {g_v_kshma};")
    lines.append("} L_expand_kshma;")

    all_v2 = under_v_list + post_v_list + [g_v_kshma, g_v_ra_81, g_v_ra_E7]
    lines.append("lookup L_pollu_v {")
    lines.append(f"  @ALL_V2 = [{' '.join(all_v2)}];")
    lines.append(f"  sub {syl_map[('ఖ', '్')]}' @ALL_V2 by {g_kh_pollu_v};")
    lines.append(f"  sub {syl_map[('శ', '్')]}' @ALL_V2 by {g_sh_pollu_v};")
    lines.append(f"  sub [{g_v_ra_81} {g_v_ra_E7}] {syl_map[('ఖ', '్')]}' by {g_kh_pollu_v};")
    lines.append(f"  sub [{g_v_ra_81} {g_v_ra_E7}] {syl_map[('శ', '్')]}' by {g_sh_pollu_v};")
    for c_k, g_target in [(("ఖ", ""), g_kh_pollu_v), (("శ", ""), g_sh_pollu_v)]:
        lines.append(f"  sub [{g_v_ra_81} {g_v_ra_E7}] {syl_map[c_k]}' {ug('్')} by {g_target};")
        lines.append(f"  sub [{g_v_ra_81} {g_v_ra_E7}] {syl_map[c_k]}' @ALL_V2 {ug('్')} by {g_target};")
        lines.append(f"  sub {syl_map[c_k]}' @ALL_V2 {ug('్')} by {g_target};")
        lines.append(f"  sub {syl_map[c_k]}' @ALL_V2 @ALL_V2 {ug('్')} by {g_target};")
    for c in TELUGU_CONSONANTS:
        if c in ("ఖ", "శ", "ఙ", "ఞ"):
            continue
        lines.append(f"  sub [{g_v_ra_81} {g_v_ra_E7}] {syl_map[(c, '')]}' {ug('్')} by {syl_map[(c, '్')]};")
        lines.append(f"  sub [{g_v_ra_81} {g_v_ra_E7}] {syl_map[(c, '')]}' @ALL_V2 {ug('్')} by {syl_map[(c, '్')]};")
        lines.append(f"  sub {syl_map[(c, '')]}' @ALL_V2 {ug('్')} by {syl_map[(c, '్')]};")
        lines.append(f"  sub {syl_map[(c, '')]}' @ALL_V2 @ALL_V2 {ug('్')} by {syl_map[(c, '్')]};")
    lines.append("} L_pollu_v;")

    lines.append("lookup L_drop_virama {")
    drop_bases = all_v2 + [g_kh_pollu_v, g_sh_pollu_v] + [syl_map[(c, "్")] for c in TELUGU_CONSONANTS if (c, "్") in syl_map]
    for vg in drop_bases:
        lines.append(f"  sub {vg} {ug('్')} by {vg};")
    lines.append("} L_drop_virama;")

    single_exp = []
    multi_exp = []
    for gname, gseq, elig, last_b in syl_defs:
        if gname == syl_map[("ఠ", "ో")]:
            out_seq = gseq[:-1] + [estem_tha_o]
        elif gname == syl_map[("ఠ", "ౌ")]:
            out_seq = gseq[:-1] + [estem_tha_au]
        else:
            out_seq = (gseq[:-1] + [elig_stem_tags[last_b]]) if elig else gseq
        if len(out_seq) == 1:
            single_exp.append((gname, out_seq[0]))
        else:
            multi_exp.append((gname, out_seq))

    if single_exp:
        lines.append("lookup L_expand_syl_1 {")
        for gname, tgt in single_exp:
            lines.append(f"  sub {gname} by {tgt};")
        lines.append("} L_expand_syl_1;")
    if multi_exp:
        lines.append("lookup L_expand_syl_n {")
        for gname, seq in multi_exp:
            lines.append(f"  sub {gname} by {' '.join(seq)};")
        lines.append("} L_expand_syl_n;")

    lines.append("lookup L_swap_pv_1 {")
    for (pv, uv), sw in swap_post_map.items():
        lines.append(f"  sub {pv} {uv} by {sw};")
    lines.append("} L_swap_pv_1;")
    lines.append("lookup L_swap_pv_2 {")
    for (pv, uv), sw in swap_post_map.items():
        lines.append(f"  sub {sw} by {uv} {pv};")
    lines.append("} L_swap_pv_2;")

    for p_idx in (1, 2):
        lines.append(f"lookup L_swap_stem_lig_{p_idx} {{")
        for b, estem in elig_stem_tags.items():
            for uv in under_v_list:
                lines.append(f"  sub {estem} {uv} by {swap_stem_map[(estem, uv)]};")
        for (estem, v), sw in tha_swap_map.items():
            lines.append(f"  sub {estem} {v} by {sw};")
        lines.append(f"}} L_swap_stem_lig_{p_idx};")
        lines.append(f"lookup L_swap_stem_exp_{p_idx} {{")
        for b, estem in elig_stem_tags.items():
            for uv in under_v_list:
                lines.append(f"  sub {swap_stem_map[(estem, uv)]} by {uv} {estem};")
        for (estem, v), sw in tha_swap_map.items():
            lines.append(f"  sub {sw} by {v} {estem};")
        lines.append(f"}} L_swap_stem_exp_{p_idx};")

    lines.append("lookup L_untag_stem {")
    for b, estem in elig_stem_tags.items():
        lines.append(f"  sub {estem} by {bg(b)};")
    lines.append(f"  sub {estem_tha_o} by {bg(0xC3)};")
    lines.append(f"  sub {estem_tha_au} by {bg(0x9A)};")
    lines.append("} L_untag_stem;")

    final_single = []
    final_multi = []
    for ch, val in ANU7["letters"].items():
        if ch in TELUGU_MATRAS_SET and ch != "ృ":
            continue
        if ord(ch) not in u_chars or ord(ch) in punct_map or ("0" <= ch <= "9"):
            continue
        seq = seq_g(val)
        if len(seq) == 1:
            final_single.append((ug(ch), seq[0]))
        else:
            final_multi.append((ug(ch), seq))
    for m in TELUGU_MATRAS:
        if m in ("ృ", "్"):
            continue
        val = ANU7["letters"].get(m)
        if val:
            seq = seq_g(val)
            if len(seq) == 1:
                final_single.append((ug(m), seq[0]))
            else:
                final_multi.append((ug(m), seq))
    ai_seq = seq_g(ANU7["letters"]["ై"])
    if len(ai_seq) == 1:
        final_single.append((g_m_ai, ai_seq[0]))
    else:
        final_multi.append((g_m_ai, ai_seq))

    for c in VATTU_CONS:
        if c == "ర":
            continue
        seq = seq_g(ANU7["vattu"]["్" + c])
        if len(seq) == 1:
            final_single.append((v_glyphs[c], seq[0]))
        else:
            final_multi.append((v_glyphs[c], seq))
    final_single.append((g_v_ra_81, bg(0x81)))
    final_single.append((g_v_ra_E7, bg(0xE7)))
    final_single.append((g_v_kshma, bg(0xEB)))
    final_single.append((g_v_nya_post, seq_g(ANU7["vattu"]["్ఞ"])[0]))
    final_single.append((g_v_ssa_under, seq_g(ANU7["vattu"]["్ష"])[0]))

    seen_s = set()
    lines.append("lookup L_final_1 {")
    for src, dst in final_single:
        if src not in seen_s:
            seen_s.add(src)
            lines.append(f"  sub {src} by {dst};")
    lines.append("} L_final_1;")

    seen_m = set()
    lines.append("lookup L_final_n {")
    for src, seq in final_multi:
        if src not in seen_m:
            seen_m.add(src)
            lines.append(f"  sub {src} by {' '.join(seq)};")
    lines.append("} L_final_n;")

    lines.append("feature psts {")
    for lk in [
        "L_merge_ai_lig", "L_merge_ai_s", "L_special_lig", "L_ctx_vattu",
        "L_ra_variant_ctx", "L_ra_variant_def", "L_syl_lig", "L_syl_single",
        "L_expand_kshma", "L_pollu_v", "L_drop_virama",
    ]:
        lines.append(f"  lookup {lk};")
    if single_exp:
        lines.append("  lookup L_expand_syl_1;")
    if multi_exp:
        lines.append("  lookup L_expand_syl_n;")
    for lk in [
        "L_swap_pv_1", "L_swap_pv_2",
        "L_swap_stem_lig_1", "L_swap_stem_exp_1",
        "L_swap_stem_lig_2", "L_swap_stem_exp_2",
        "L_untag_stem",
    ]:
        lines.append(f"  lookup {lk};")
    lines.append("} psts;")

    lines.append("feature calt {")
    lines.append("  lookup L_final_1;")
    lines.append("  lookup L_final_n;")
    lines.append("} calt;")

    addOpenTypeFeaturesFromString(tt, "\n".join(lines))
    normalize_metadata(tt, family_display, ps_name, is_telugu=True)
    tt.save(out_path)
    return is_rtl


def build_special_font(src_path, out_path, family_display, ps_name, is_numbers=False):
    tt = TTFont(src_path)
    cmap30 = tt["cmap"].getcmap(3, 0).cmap
    new_cmap = {}
    for cp, gn in cmap30.items():
        new_cmap[cp] = gn
        if 0xF020 <= cp <= 0xF0FF:
            new_cmap[cp - 0xF000] = gn
    if is_numbers:
        for d in range(10):
            if (0xF030 + d) in cmap30:
                new_cmap[0x0C66 + d] = cmap30[0xF030 + d]
    sub31 = CmapSubtable.newSubtable(4)
    sub31.platformID, sub31.platEncID, sub31.language = 3, 1, 0
    sub31.cmap = dict(new_cmap)

    sub03 = CmapSubtable.newSubtable(4)
    sub03.platformID, sub03.platEncID, sub03.language = 0, 3, 0
    sub03.cmap = dict(new_cmap)

    tt["cmap"].tables = [sub03, sub31]
    normalize_metadata(tt, family_display, ps_name, is_telugu=is_numbers)
    tt.save(out_path)


def process_one(src_path):
    fn = os.path.basename(src_path)
    tt_meta = TTFont(src_path)
    orig_fam = next((r.toUnicode() for r in tt_meta["name"].names if r.nameID == 1), fn.rsplit(".", 1)[0])
    tt_meta.close()

    spaced = space_camel(orig_fam)
    family_display = f"AV {spaced}"
    ps_name = "AV-" + re.sub(r"[^A-Za-z0-9]", "", orig_fam)
    out_file = f"AV_{re.sub(r'[^A-Za-z0-9]', '', orig_fam)}.ttf"
    out_path = os.path.join(OUT_DIR, out_file)

    if fn.startswith("TELUN"):
        build_special_font(src_path, out_path, family_display, ps_name, is_numbers=True)
        cat = "numbers"
        ra_type = None
    elif fn.startswith(("DIN", "ANUSO", "ANUST")):
        build_special_font(src_path, out_path, family_display, ps_name, is_numbers=False)
        cat = "dingbats"
        ra_type = None
    else:
        is_rtl = build_telugu_font(src_path, out_path, family_display, ps_name)
        cat = "calligraphy" if is_rtl else "telugu"
        ra_type = "rtl" if is_rtl else "ltr"

    return {
        "file": out_file,
        "source": fn,
        "name": family_display,
        "originalName": spaced,
        "category": cat,
        "raType": ra_type,
        "size": os.path.getsize(out_path),
    }


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    # Remove stale files in OUT_DIR
    for old in glob.glob(os.path.join(OUT_DIR, "*.ttf")):
        os.remove(old)

    files = sorted(glob.glob(os.path.join(ANU_DIR, "*.TTF")) + glob.glob(os.path.join(ANU_DIR, "*.ttf")))
    print(f"Building {len(files)} AltarVision Friendly Fonts into {OUT_DIR}...")
    t0 = time.time()

    results = []
    with concurrent.futures.ProcessPoolExecutor() as ex:
        for res in ex.map(process_one, files):
            results.append(res)

    results.sort(key=lambda r: ({"telugu": 0, "calligraphy": 1, "numbers": 2, "dingbats": 3}[r["category"]], r["originalName"]))

    with open(os.path.join(OUT_DIR, "manifest.json"), "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2)
    with open(os.path.join(OUT_DIR, "manifest.js"), "w", encoding="utf-8") as f:
        f.write("window.FRIENDLY_FONTS = " + json.dumps(results) + ";\n")

    total_mb = sum(r["size"] for r in results) / (1024 * 1024)
    print(f"Built {len(results)} fonts ({total_mb:.2f} MB) in {time.time()-t0:.2f}s")


if __name__ == "__main__":
    main()
