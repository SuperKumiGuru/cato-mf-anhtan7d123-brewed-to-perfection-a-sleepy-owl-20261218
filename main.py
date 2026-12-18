#!/usr/bin/env python3
"""Sleepy owl barista latte-art -- generates /output/entry.png (1024x1024)."""
# Sleepy Owl Barista — crooked heart foam, milk stream, cozy shelves
import os, math, struct, zlib


W = 1024
H = 1024


def cl(v):
    return max(0, min(255, int(v)))


def rr(px, y, xlo, xhi, r, g, b):
    """Fill one row."""
    for x in range(max(0, min(xlo, xhi)), min(W - 1, max(xlo, xhi)) + 1):
        o = (y * W + x) * 3
        px[o] = cl(r)
        px[o + 1] = cl(g)
        px[o + 2] = cl(b)


def fill_circle(px, cx, cy, rad, r, g, b):
    """Fill a circle by iterating y then computing x span."""
    for dy in range(rad + 1):
        dx_max = int(math.sqrt(max(0, rad * rad - dy * dy))) if rad > dy else 0
        row_y = cy + dy
        if row_y < 0 or row_y >= H:
            continue
        for x in range(cx - dx_max, cx + dx_max + 1):
            rr(px, row_y, x, x, r, g, b)
        # bottom mirror
        row_bot = cy - dy
        if dy > rad or row_bot < 0 or row_bot >= H:
            continue
        for x in range(cx - dx_max, cx + dx_max + 1):
            rr(px, row_bot, x, x, r, g, b)


def main():
    px = bytearray(W * H * 3)

    # ===== BACKGROUND: warm wood wall gradient (0-720) =====
    for y in range(720):
        t = float(y) / 719.0
        rr(px, y, 0, W - 1, cl(104 - int(26 * t)),
           cl(80 - int(24 * t)), cl(52 - int(16 * t)))

    # ===== TABLE SURFACE (720-1024) =====
    for y in range(720, H):
        t = float(y - 720) / max(H - 721, 1)
        rr(px, y, 0, W - 1, cl(54 + int(94 * t)),
           cl(16 + int(68 * t)), cl(34 + int(10 * t)))

    # ===== SHELVES (three horizontal bands) =====
    for sy in [170, 348, 520]:
        for offset in range(-3, 4):
            yl = sy + offset
            if not (0 <= yl < H):
                continue
            dk = abs(offset) * 16
            rr(px, yl, 0, W - 1, cl(156 - dk), cl(122 - dk // 2),
               cl(88 - dk // 3))

    # ===== JARS on shelves (blurred blobs) =====
    jar_x = [200, 440, 705, 345, 600, 855]
    jar_y = [156, 172, 162, 332, 348, 335]
    for jx, jy in zip(jar_x, jar_y):
        jr = 14 + ((jx * 7) % 6)
        for yjd in range(jy - jr, jy + jr + 1):
            dx_j = int(math.sqrt(max(0, jr * jr - (yjd - jy) * (yjd - jy)))) if abs(yjd - jy) < jr else max(5, jr // 2)
            if not (0 <= yjd < H):
                continue
            for xjd in range(jx - dx_j, jx + dx_j + 1):
                shd = abs(xjd - jx) * 3 + abs(yjd - jy)
                rr(px, yjd, xjd, xjd, cl(98 + 20 - shd),
                   cl(86 + 6 - shd // 2), cl(58))

    # ===== OWL BODY (brown oval at ~370,540) =====
    ox_b = 370
    oy_b = 540
    rx_b = 148
    ry_b = 172
    for yob in range(oy_b - ry_b, min(H, oy_b + ry_b + 1)):
        ddyo = float(yob) - oy_b
        xdo = int(math.sqrt(max(0, rx_b * rx_b - int((rx_b * rx_b / float(ry_b * ry_b)) * ddyo * ddyo)))) if abs(ddyo) < ry_b else 1
        for xob in range(ox_b - xdo, ox_b + xdo + 1):
            dxo2 = abs(xob - ox_b) / max(xdo, 1)
            drko = int(dxo2 * dxo2 * 8)
            rr(px, yob, xob, xob, cl(136 - drko), cl(92), cl(54))

    # Belly highlight (lighter center patch on body)
    for ybh in range(oy_b - 80, min(H, oy_b + 78)):
        ddyo2 = float(ybh) - oy_b
        xdh = int(math.sqrt(max(0, (140 * 140) - int(((140.0 * 140.0) / (165.0 * 165.0)) * ddyo2 * ddyo2)))) if abs(ddyo2) < 165 else 1
        for xbh in range(ox_b - xdh, ox_b + xdh + 1):
            dxin = abs(xbh - ox_b) / max(xdh, 1)
            if dxin < 0.35:
                brighten = int((1 - dxin * 3) ** 4 * 70)
                o = (ybh * W + xbh) * 3
                px[o] = cl(px[o] + max(0, cl(brighten / 2)))
                px[o + 1] = cl(px[o + 1] + max(0, brighten))
                px[o + 2] = cl(px[o + 2] + max(0, brighten * 3 // 4))

    # ===== OWL HEAD (oval on top of body at ~370,392) =====
    hx = ox_b
    hy_h = oy_b - 148
    rx_h = 106
    ry_h = 106
    for yoh in range(hy_h - ry_h, min(H, hy_h + ry_h + 1)):
        ddhy2 = float(yoh) - hy_h
        xdh2 = int(math.sqrt(max(0, rx_h * rx_h - int((rx_h * rx_h / float(ry_h * ry_h)) * ddhy2 * ddhy2)))) if abs(ddhy2) < ry_h else 1
        for xoh in range(hx - xdh2, hx + xdh2 + 1):
            dxh3 = abs(xoh - hx) / max(xdh2, 1)
            drkh = int(dxh3 * dxh3 * 6)
            rr(px, yoh, xoh, xoh, cl(136 - drkh), cl(92), cl(54))

    # ===== FACE DISCS (two light circles on head) =====
    for fxc in [ox_b - 40, ox_b + 40]:
        fill_circle(px, fxc, hy_h + 8, 34, 242, 230, 202)

    # ===== EYES (two circles with golden irises + pupils + shine) =====
    for exx in [ox_b - 40, ox_b + 40]:
        ey_center = hy_h + 9
        # White of eye
        fill_circle(px, exx, ey_center, 30, 250, 244, 218)
        # Golden iris ring — slightly thicker top rim for sleepy droop
        fill_circle(px, exx, ey_center - 2, 18, 238, 208, 56)
        # Pupil (darkest center)
        for psy in range(ey_center - 8, ey_center + 6):
            dy_p = float(psy) - ey_center
            dw_p = int(math.sqrt(max(0, 12 * 12 - dy_p * dy_p))) if abs(dy_p) < 12 else max(3, 12 // 2)
            for psx in range(exx - dw_p, exx + dw_p + 1):
                px[(psy * W + psx) * 3] = 14
                px[(psy * W + psx) * 3 + 1] = 14
                px[(psy * W + psx) * 3 + 2] = 12

        # Eye shine (white highlight, upper-right quadrant)
        for sdy in range(-3, 4):
            for sdx in range(-3, 4):
                if (sdx - 0.5) ** 2 + (sdy - 0.5) ** 2 <= 7:
                    sx_h = exx + 9 + sdx
                    sy_v = ey_center - 9 + sdy
                    if 0 <= sx_h < W and 0 <= sy_v < H:
                        o_sh = (sy_v * W + sx_h) * 3
                        px[o_sh] = 255; px[o_sh + 1] = 255; px[o_sh + 2] = 255

    # ===== HALF-SHUT EYELID on right eye =====
    lid_center_x = ox_b + 40
    lid_center_y = hy_h + 9
    for xel in range(lid_center_x - 38, lid_center_x + 40):
        t_el = ((xel - lid_center_x) / max(38, 1)) ** 2
        lid_top_y = int(lid_center_y - 16 - 12 * (1 - t_el))
        for ly in range(lid_top_y, min(H, lid_top_y + 7)):
            shd_e = abs(float(ly) - lid_center_y) * 2
            rr(px, ly, xel, xel, cl(136 - shd_e), cl(92 - shd_e // 2), cl(max(0, 54 - shd_e)))

    # ===== BEAK (small brown triangle on face right side) =====
    for ybk in range(hy_h + 40, hy_h + 56):
        tbk = float(ybk - hy_h - 40) / max(16, 1)
        bbw = max(0, int(13 * (1 - tbk)))
        if bbw > 0:
            rr(px, ybk, ox_b + 8 - bbw, ox_b + 8 + bbw, cl(220 - bbw), cl(174), cl(56))

    # ===== APRON (green bib on chest) =====
    for yapn in range(max(0, oy_b - 30), min(H, oy_b + 145)):
        ta = max(1.0, min(float(yapn - oy_b + 30) / max(oy_b + 145 - oy_b + 30, 1), 2.0))
        hwa = max(5, int(88 * (0.5 + 0.5 * ta)))
        for xapn in range(ox_b - hwa, ox_b + hwa):
            dda2 = abs(xapn - ox_b) / max(hwa, 1)
            shapn = int(dda2 * dda2 * 8)
            rr(px, yapn, xapn, xapn, cl(98), cl(138 - shapn // 2), cl(88))

    # Apron pocket row (single highlight line through apron center)
    pyr_row = oy_b + 55
    if 0 <= pyr_row < H:
        rr(px, pyr_row, ox_b - 28, ox_b + 24, cl(160), cl(200), cl(128))

    # ===== WINGS (dark brown feather shapes on sides) =====
    for wside in [-1, 1]:
        wc = ox_b + wside * 130
        for wy_wng in range(max(0, oy_b - 50), min(H, oy_b + 152)):
            ww_t = float(wy_wng - oy_b + 50) / max(oy_b + 152 - oy_b + 49, 1)
            hw_wng = max(3, int(22 * (ww_t ** 1.7) if ww_t < 1 else 1))
            for xwng in range(wc - hw_wng, wc + hw_wng + 1):
                ddx_w = abs(xwng - wc) / max(hw_wng, 1)
                shd_w = int(ddx_w * ddx_w * 6)
                rr(px, wy_wng, xwng, xwng, cl(98), cl(int(68 - ww_t * 50)), cl(max(0, 40)))

    # ===== EAR TUFFS (triangular plumes on top of head) =====
    for tc in [hx - 32, hx + 32]:
        for ytuft in range(hy_h - 2, hy_h + 6):
            t_tu = max(0.0, float(ytuft - hy_h) / max(38, 1))
            hwt = max(2, int(28 * (1 - t_tu)))
            rr(px, ytuft, tc - hwt, tc + hwt, cl(cl(106 - t_tu * 20)), cl(74), cl(48))

    # ===== FEET (two small shapes under body) =====
    fill_circle(px, ox_b - 30, oy_b + 174, 9, cl(194), cl(136), cl(68))
    fill_circle(px, ox_b + 30, oy_b + 174, 9, cl(194), cl(136), cl(68))

    # ===== MUG (cream ceramic at right side ~718,848, radius 52) =====
    mx_m = 718; my_m = 848; mgr = 52
    for col_x in range(mx_m - mgr - 8, mx_m + mgr + 9):
        dx_col = float(abs(col_x - mx_m)) / max(mgr + 6, 1)
        if dx_col > 1.1:
            continue
        bulge = max(0, int(7 * (1 - 4 * ((dx_col - 0.5) ** 2)))) if dx_col < 1 else 0
        col_hw = max(3, mgr + bulge - int(abs(dx_col) * mgr))
        for ymg in range(my_m - mgr + 4, my_m + mgr + 6):
            dy_mgmt = float(ymg - my_m) / max(mgr, 1)
            if abs(dy_mgmt) > 0.95:
                shd_mg_out = int(abs(dy_mgmt) * 24)
            else:
                shd_mg_out = 0
            dx_inner = float(col_x - mx_m) / max(col_hw, 1)
            rd_in = int(dx_inner ** 2 * 5 + shd_mg_out)
            rr(px, ymg, col_x, col_x, cl(248), cl(cl(238 - shd_mg_out // 3)), cl(cl(222)))

    # ===== MUG RIM (slightly darker top edge) =====
    for yr_rim in range(my_m - mgr + 1, my_m - mgr + 5):
        dw_rm = int(math.sqrt(max(0, (mgr + 4) ** 2 - (yr_rim - my_m) ** 2))) if abs(yr_rim - my_m) < mgr else max(3, mgr // 3)
        for xr in range(mx_m - dw_rm, mx_m + dw_rm):
            sh_rm = int(abs(xr - mx_m) * 1.5)
            rr(px, yr_rim, xr, xr, cl(218 - sh_rm // 2), cl(206), cl(cl(192)))

    # ===== COFFEE (brown fill in top portion of mug) =====
    for y_coffee in range(my_m - mgr + 14, my_m + mgr):
        dy_cf2 = abs(float(y_coffee) - my_m)
        if dy_cf2 <= mgr - 8:
            dw_cf2 = int(math.sqrt(max(0, (mgr - 8) ** 2 - dy_cf2 * dy_cf2)))
            for x_cf in range(mx_m - dw_cf2, mx_m + dw_cf2):
                dx_cff = abs(float(x_cf - mx_m)) / max(dw_cf2, 1)
                sh_cf = int(dx_cff * dx_cff * 4)
                rr(px, y_coffee, x_cf, x_cf, cl(162), cl(cl(118 - sh_cf // 3)), cl(max(0, 72)))

    # ===== FOAM (light ring at coffee surface) =====
    for yfm in range(my_m - mgr + 5, min(my_m - mgr + 9, H)):
        dy_fm = float(yfm - my_m)
        dw_fm = int(math.sqrt(max(0, (mgr - 4) ** 2 - dy_fm * dy_fm))) if abs(dy_fm) < mgr else max(6, mgr // 3)
        for xfm in range(mx_m - dw_fm, mx_m + dw_fm):
            rr(px, yfm, xfm, xfm, cl(248), cl(242), cl(cl(232)))

    # ===== MUG HANDLE (D-loop on right side) =====
    for angl_h in range(0, 181):
        rad_man = float(angl_h) * math.pi / 180.0
        h_xv = int(mx_m + mgr * 0.35 + 4 * math.cos(rad_man))
        h_yv = my_m - int(34 * math.sin(rad_man))
        for dhx in range(-5, 6):
            for dhy in range(-5, 6):
                if (dhx ** 2 + dhy ** 2) <= 18:
                    py_man = h_yv + dhy
                    px_man = h_xv + dhx
                    if 0 <= px_man < W and 0 <= py_man < H:
                        o_man = (py_man * W + px_man) * 3
                        px[o_man] = cl(218); px[o_man + 1] = cl(206); px[o_man + 2] = cl(192)

    # ===== MILK POURING ARC (from owl side toward mug top) =====
    for x_milk in range(ox_b + 25, mx_m - 4):
        t_arc = float(x_milk - ox_b - 25) / max(mx_m - ox_b - 29, 1)
        # Fixed: linear-interpolated base from wing-line height to mug rim.
        y_start = oy_b - 62     # ~478 – milk leaves near owl wing
        y_end   = my_m - mgr + 6  # ~786 – mug opening level
        y_base_mc = int(y_start * (1 - t_arc) + y_end * t_arc)
        dip_mc = int(20 * math.sin(t_arc * math.pi))
        sw_milk = max(3, min(8, int(6 / (1 + ((t_arc - 0.45) ** 2 * 7))))) if abs(t_arc - 0.45) < 0.5 else max(4, int(7 * (min(t_arc, 1 - t_arc) / 0.55) ** 3))
        for ddy_m in range(-sw_milk, sw_milk + 1):
            py_mc = y_base_mc + dip_mc + ddy_m
            if 0 <= py_mc < H:
                ia_mc = (py_mc * W + x_milk) * 3
                px[ia_mc] = cl(254); px[ia_mc + 1] = cl(248); px[ia_mc + 2] = cl(cl(240 - abs(ddy_m) * 3))

    # CROOKED HEART in foam (hilariously lopsided!)
    crx_h = mx_m; cry_h = my_m - mgr + 4 - 12   # sit on foam surface
    for yn_hrt in range(max(0, cry_h - 38), min(cry_h + 42, H)):
        dy_hrt = float(yn_hrt) - cry_h
        for xn_hrt in range(max(0, crx_h - 40), min(W, crx_h + 38)):
            dx_hrt = (float(xn_hrt) - crx_h) + int(dy_hrt * 0.25)
            norm_d = ((dx_hrt ** 2) + (dy_hrt ** 2 * 1.1)) / max(1400, dy_hrt ** 2 + dx_hrt ** 2 + 1)
            if norm_d < 1.0 and dy_hrt > -8:
                shade_v = int(dx_hrt * 0.8)
                i_hrt = (yn_hrt * W + xn_hrt) * 3
                px[i_hrt] = cl(210 + shade_v)
                px[i_hrt + 1] = cl(46 - int(abs(dy_hrt)))
                px[i_hrt + 2] = cl(38 - int(abs(dx_hrt) * 0.5))

    # ===== STEAM WISPS (wavy lines from mug top) =====
    for wi_s in range(7):
        bxs = mx_m - 44 + wi_s * 14
        base_ys = my_m - mgr + int(wi_s * 3)
        segs_s = 65 + wi_s * 16
        for ss_t in range(segs_s):
            ts_v = float(ss_t) / max(200, segs_s)
            sway_v = int(math.sin(ss_t * 0.08 + bxs * 0.03) * 8 * ts_v * (ts_v if ts_v < 0.7 else 1.4 - ts_v))
            for ddx_st in range(-2, 3):
                for ddy_st in range(-2, 3):
                    y_ps = base_ys - ss_t + ddy_st
                    x_ps = bxs + sway_v + ddx_st
                    if 0 <= x_ps < W and 0 <= y_ps < H:
                        ips_v = y_ps * W + x_ps
                        px[ips_v * 3] = cl(255); px[ips_v * 3 + 1] = cl(255); px[ips_v * 3 + 2] = cl(cl(252 - int(ts_v * 40)))

    # ===== COFFEE BEANS on table (small dark ovals scattered) =====
    bean_locs = [(165, 765), (318, 778), (495, 770), (618, 758)]
    for bx_c, by_c in bean_locs:
        bw_c = max(2, min(8, 5 + ((bx_c * 7) % 3)))
        bh_c = max(2, bw_c // 2 + 1)
        for yy_bc in range(max(0, by_c - bh_c), min(H, by_c + bh_c)):
            dy_b2 = abs(float(yy_bc) - by_c) / (bh_c + 1)
            hw_b = max(1, int(bw_c * (1 - dy_b2 * dy_b2))) if dy_b2 < 1 else 0
            cx_cb = bx_c + ((yy_bc * 3) % 5) - 2
            for xx_bc in range(max(0, cx_cb - hw_b), min(W, cx_cb + hw_b + 1)):
                ibc_v = (yy_bc * W + xx_bc) * 3
                px[ibc_v] = cl(76); px[ibc_v + 1] = cl(52); px[ibc_v + 2] = cl(32)

    # ===== FAIRY LIGHTS (warm dots on shelves for cozy glow) =====
    light_pts = [(185, 142, 3), (428, 170, 4), (692, 158, 3), (338, 318, 4), (588, 342, 3), (826, 330, 3)]
    for lx_g, ly_g, glow_r in light_pts:
        for dy_ld in range(-glow_r, glow_r + 1):
            dx_lr = max(1, int(math.sqrt(max(0, glow_r * glow_r - dy_ld * dy_ld)))) if glow_r > abs(dy_ld) else max(3, glow_r // 2)
            for xl_g in range(lx_g - dx_lr, lx_g + dx_lr + 1):
                ly_v = ly_g + dy_ld
                if not (0 <= ly_v < H):
                    continue
                dist_sq_g = ((xl_g - lx_g) ** 2 + (ly_v - ly_g) ** 2) / max(glow_r * glow_r, 1)
                alpha_g = int(140 * (1 - dist_sq_g))
                if alpha_g > 8:
                    ig = ly_v * W + xl_g
                    px[ig * 3] = cl(255); px[ig * 3 + 1] = cl(cl(238 - glow_r * 3)); px[ig * 3 + 2] = cl(max(0, cl(210 - glow_r * 4)))

    # ===== WRITE PNG TO FILE =====
    outpath = "/output/entry.png"
    os.makedirs(os.path.dirname(outpath), exist_ok=True)

    raw_rows = bytearray()
    for y_row in range(H):
        raw_rows.append(0)  # filter byte per zlib row
        off_y = y_row * W * 3
        for x_row in range(W):
            off_x = off_y + x_row * 3
            raw_rows.append(px[off_x])
            raw_rows.append(px[off_x + 1])
            raw_rows.append(px[off_x + 2])

    def crc32_bytes(data):
        import binascii
        return binascii.crc32(data) & 0xffffffff

    sig = b'\x89PNG\r\n\x1a\n'
    w = struct.pack('>I', W)
    h = struct.pack('>I', H)
    depth_ch = struct.pack('>BB', 8, 2)  # 8-bit depth, TrueColor (no alpha)
    ihdr_data = w + h + depth_ch + b'\x00\x00\x00'
    compressed = zlib.compress(bytes(raw_rows), level=9)

    chunks = bytearray()
    for name_raw, data_chunks in [(b'IHDR', ihdr_data), (b'IDAT', compressed), (b'IEND', b'')]:
        length_raw = struct.pack('>I', len(data_chunks))
        crc_val = struct.pack('>I', crc32_bytes(name_raw + data_chunks))
        chunks += length_raw + name_raw + data_chunks + crc_val

    with open(outpath, 'wb') as fout:
        fout.write(sig)
        fout.write(bytes(chunks))


if __name__ == '__main__':
    main()

