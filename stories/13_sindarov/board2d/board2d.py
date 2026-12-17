# 2D chess board animator for #13 (green/cream board, open-licensed cburnett pieces from python-chess, White at the bottom).
# Pieces slide with ease-out, the last move is highlighted, the !! badge pops on the destination square's corner, check = red king square.
# Usage: from board2d import Board2D;  B = Board2D(fen, size=1000);  B.move('Rxf3', t0); B.frame(t) -> RGBA image
import io, math, os, sys
import chess, chess.svg, cairosvg
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, '../../..'))
sys.path.insert(0, os.path.join(REPO, 'brand')); from brilliant_badge import badge
FONT = os.path.join(REPO, 'brand/fonts/InterDisplay-Black.otf')
LIGHT, DARK = (238, 238, 210), (118, 150, 86)          # classic green tournament board colours
HL_L, HL_D = (246, 246, 105), (186, 202, 43)            # last-move highlight
CHECK = (235, 70, 60)
def _png(svg, px): return Image.open(io.BytesIO(cairosvg.svg2png(bytestring=svg.encode(), output_width=px, output_height=px))).convert('RGBA')
ease = lambda u: 1 - (1 - max(0, min(1, u))) ** 3

class Board2D:
    def __init__(self, fen, size=1000):
        self.b0 = chess.Board(fen); self.S = size; self.q = size // 8; self.moves = []; self._pc = {}
        self.font = ImageFont.truetype(FONT, int(self.q * 0.2)); self._badge = badge(400)
    def piece_img(self, p):
        k = p.symbol()
        if k not in self._pc: self._pc[k] = _png(chess.svg.piece(p, size=self.q), self.q)
        return self._pc[k]
    def move(self, san, t0, dur=0.28, brilliant=False):
        self.moves.append((san, t0, dur, brilliant)); return self
    def xy(self, sq):
        return chess.square_file(sq) * self.q, (7 - chess.square_rank(sq)) * self.q
    def frame(self, t):
        bd = self.b0.copy(); moving = None; last = None; badge_t = None
        for san, t0, dur, bril in self.moves:
            if t < t0: break
            mv = bd.parse_san(san)
            if t < t0 + dur: moving = (bd.piece_at(mv.from_square), mv, (t - t0) / dur, bd.copy()); break
            bd.push(mv); last = mv; badge_t = (t - t0 - dur) if bril else None
        q, S = self.q, self.S; im = Image.new('RGBA', (S, S)); d = ImageDraw.Draw(im)
        ref = moving[3] if moving else bd
        for sq in chess.SQUARES:
            x, y = self.xy(sq); light = (chess.square_file(sq) + chess.square_rank(sq)) % 2 == 1
            c = LIGHT if light else DARK
            if last and sq in (last.from_square, last.to_square) and not moving: c = HL_L if light else HL_D
            if moving and sq in (moving[1].from_square, moving[1].to_square): c = HL_L if light else HL_D
            d.rectangle([x, y, x + q, y + q], fill=c)
        for sq in chess.SQUARES:                                   # coordinates like a real online board
            x, y = self.xy(sq); light = (chess.square_file(sq) + chess.square_rank(sq)) % 2 == 1; col = DARK if light else LIGHT
            if chess.square_file(sq) == 0: d.text((x + 6, y + 4), str(chess.square_rank(sq) + 1), font=self.font, fill=col)
            if chess.square_rank(sq) == 0: d.text((x + q - 6, y + q - 4), 'abcdefgh'[chess.square_file(sq)], font=self.font, fill=col, anchor='rd')
        if not moving and bd.is_check():
            k = bd.king(bd.turn); x, y = self.xy(k)
            g = Image.new('RGBA', (q, q)); gd = ImageDraw.Draw(g)
            for r in range(q // 2, 0, -2): gd.ellipse([q / 2 - r, q / 2 - r, q / 2 + r, q / 2 + r], fill=CHECK + (int(200 * (1 - r / (q / 2))),))
            im.alpha_composite(g, (x, y))
        for sq, p in ref.piece_map().items():
            if moving and sq in (moving[1].from_square, moving[1].to_square) and (sq == moving[1].from_square or True):
                if sq == moving[1].from_square: continue
                if sq == moving[1].to_square and moving[2] > 0.85: continue   # captured piece vanishes as the slider lands
            im.alpha_composite(self.piece_img(p), self.xy(sq))
        if moving:
            p, mv, u, _ = moving; (x0, y0), (x1, y1) = self.xy(mv.from_square), self.xy(mv.to_square); e = ease(u)
            lift = 1 + 0.12 * math.sin(math.pi * u)
            pi = self.piece_img(p).resize((int(q * lift), int(q * lift)))
            im.alpha_composite(pi, (int(x0 + (x1 - x0) * e - (pi.width - q) / 2), int(y0 + (y1 - y0) * e - (pi.height - q) / 2)))
        if badge_t is not None and last:                       # pops BIG over the square, then settles on its corner
            u = badge_t; x, y = self.xy(last.to_square)
            k = min(1, max(0, (u - 0.45) / 0.3)); k = k * k * (3 - 2 * k)
            pop = 1 + 0.5 * math.exp(-u * 7) * math.cos(u * 16) if u < 2 else 1
            size = q * (2.0 * (1 - k) + 0.95 * k) * pop
            b = self._badge.resize((max(1, int(size * 1.6)), max(1, int(size * 1.6))))
            cx = (x + q / 2) * (1 - k) + (x + q * 0.92) * k; cy = (y + q / 2) * (1 - k) + (y + q * 0.08) * k
            im.alpha_composite(b, (int(cx - b.width / 2), int(cy - b.height / 2)))
        return im
