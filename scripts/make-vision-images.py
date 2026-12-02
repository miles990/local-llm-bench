#!/usr/bin/env python3
"""Draws the synthetic test images in prompts/vision/ (screenshots, charts, UI) with Pillow. Needs a CJK font (macOS STHeiti).
Run: <python with Pillow> scripts/make-vision-images.py   (Splash's bundled python has Pillow; or `pip install pillow`).
The three photos (photo-*.jpg) are public-domain Wikimedia Commons files, see prompts/vision/SOURCES.md."""
import os
from PIL import Image, ImageDraw, ImageFont
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "prompts", "vision")
FONT = "/System/Library/Fonts/STHeiti Medium.ttc"
F = lambda n: ImageFont.truetype(FONT, n)

def img(w, h, bg="white"): im = Image.new("RGB", (w, h), bg); return im, ImageDraw.Draw(im)
def save(im, n): im.save(os.path.join(OUT, n + ".png"))

# --- OCR 1: chat screenshot
im, d = img(900, 520, "#ededed"); d.rectangle([0, 0, 900, 70], fill="#f7f7f7"); d.text((40, 18), "小美", font=F(34), fill="black")
d.rounded_rectangle([60, 110, 560, 200], 16, fill="white"); d.text((84, 128), "你到了嗎？", font=F(34), fill="black")
d.rounded_rectangle([220, 240, 860, 400], 16, fill="#95ec69")
d.text((244, 256), "明天下午三點在台北車站", font=F(36), fill="black"); d.text((244, 306), "二號出口集合，記得帶雨傘。", font=F(36), fill="black")
d.text((700, 430), "已讀 14:22", font=F(22), fill="#888"); save(im, "ocr-chat")
# --- OCR 2: receipt
im, d = img(700, 640, "white"); d.text((200, 30), "山間咖啡 收據", font=F(40), fill="black"); d.line([40, 100, 660, 100], fill="black", width=2)
for i, (n, p) in enumerate([("拿鐵", "NT$120"), ("起司蛋糕", "NT$95"), ("冰美式", "NT$80")]):
    d.text((60, 130 + i * 60), n, font=F(34), fill="black"); d.text((480, 130 + i * 60), p, font=F(34), fill="black")
d.line([40, 330, 660, 330], fill="black", width=2); d.text((60, 360), "合計", font=F(40), fill="black"); d.text((460, 360), "NT$295", font=F(40), fill="black")
d.text((60, 460), "2026/11/28 19:03　謝謝光臨", font=F(26), fill="#555"); save(im, "ocr-receipt")
# --- OCR 3: notice
im, d = img(900, 560, "#1b3a6b"); d.rectangle([30, 30, 870, 530], outline="white", width=4); d.text((380, 60), "公告", font=F(56), fill="#ffd54a")
d.text((90, 190), "本館每週一休館", font=F(50), fill="white"); d.text((90, 300), "開放時間：週二至週日", font=F(40), fill="white")
d.text((90, 370), "上午 09:00 – 下午 17:00", font=F(40), fill="white"); save(im, "ocr-notice")
# --- chart 1: bar
im, d = img(900, 600, "white"); d.text((300, 20), "各季營收（萬元）", font=F(36), fill="black")
x0, y0, x1, y1 = 120, 520, 840, 100
for v in range(0, 81, 20):
    y = y0 - (y0 - y1) * v / 80; d.line([x0, y, x1, y], fill="#ccc", width=1); d.text((60, y - 14), str(v), font=F(26), fill="black")
d.line([x0, y0, x1, y0], fill="black", width=3); d.line([x0, y0, x0, y1], fill="black", width=3)
for i, (q, v) in enumerate([("Q1", 30), ("Q2", 45), ("Q3", 25), ("Q4", 60)]):
    xa = x0 + 40 + i * 170; ya = y0 - (y0 - y1) * v / 80; d.rectangle([xa, ya, xa + 110, y0], fill="#3b82f6"); d.text((xa + 30, y0 + 12), q, font=F(30), fill="black")
save(im, "chart-bar")
# --- chart 2: line
im, d = img(900, 600, "white"); d.text((250, 20), "1–6 月平均氣溫（°C）", font=F(36), fill="black")
for v in range(10, 31, 5):
    y = y0 - (y0 - y1) * (v - 10) / 20; d.line([x0, y, x1, y], fill="#ccc", width=1); d.text((60, y - 14), str(v), font=F(26), fill="black")
d.line([x0, y0, x1, y0], fill="black", width=3); d.line([x0, y0, x0, y1], fill="black", width=3)
pts = []
for i, v in enumerate([14, 16, 20, 24, 28, 26]):
    x = x0 + 60 + i * 130; y = y0 - (y0 - y1) * (v - 10) / 20; pts.append((x, y)); d.text((x - 18, y0 + 12), f"{i+1}月", font=F(28), fill="black")
d.line(pts, fill="#e11d48", width=5)
for p in pts: d.ellipse([p[0] - 8, p[1] - 8, p[0] + 8, p[1] + 8], fill="#e11d48")
save(im, "chart-line")
# --- chart 3: pie
im, d = img(900, 600, "white"); d.text((280, 20), "水果銷量占比", font=F(36), fill="black")
d.pieslice([150, 110, 550, 510], -90, 90, fill="#ef4444"); d.pieslice([150, 110, 550, 510], 90, 198, fill="#facc15"); d.pieslice([150, 110, 550, 510], 198, 270, fill="#fb923c")
for i, (n, c) in enumerate([("蘋果 50%", "#ef4444"), ("香蕉 30%", "#facc15"), ("橘子 20%", "#fb923c")]):
    d.rectangle([620, 220 + i * 70, 660, 260 + i * 70], fill=c); d.text((680, 222 + i * 70), n, font=F(34), fill="black")
save(im, "chart-pie")
# --- UI 1: settings
im, d = img(600, 700, "#f2f2f7"); d.text((220, 30), "設定", font=F(44), fill="black")
for i, (n, on) in enumerate([("Wi-Fi", True), ("藍牙", False), ("飛航模式", False), ("行動數據", True)]):
    y = 120 + i * 120; d.rounded_rectangle([30, y, 570, y + 90], 18, fill="white"); d.text((60, y + 24), n, font=F(36), fill="black")
    d.rounded_rectangle([440, y + 22, 530, y + 68], 23, fill="#34c759" if on else "#c7c7cc"); cx = 507 if on else 463; d.ellipse([cx - 19, y + 26, cx + 19, y + 64], fill="white")
save(im, "ui-settings")
# --- UI 2: dialog
im, d = img(700, 500, "#555"); d.rounded_rectangle([60, 90, 640, 400], 24, fill="white"); d.text((130, 130), "確定要刪除這張照片嗎？", font=F(36), fill="black")
d.text((130, 200), "刪除後無法復原。", font=F(30), fill="#666")
d.rounded_rectangle([100, 290, 320, 370], 16, fill="#d1d5db"); d.text((170, 311), "取消", font=F(36), fill="black")
d.rounded_rectangle([380, 290, 600, 370], 16, fill="#dc2626"); d.text((450, 311), "刪除", font=F(36), fill="white"); save(im, "ui-dialog")
# --- UI 3: cart
im, d = img(640, 760, "#f8fafc"); d.rectangle([0, 0, 640, 90], fill="#0f172a"); d.text((30, 24), "購物車", font=F(40), fill="white")
d.ellipse([540, 22, 590, 72], outline="white", width=4); d.ellipse([565, 8, 605, 48], fill="#ef4444"); d.text((576, 11), "3", font=F(30), fill="white")
for i, (n, p) in enumerate([("咖啡豆 200g", "$180"), ("濾紙 100入", "$90"), ("手沖壺", "$180")]):
    y = 130 + i * 120; d.rounded_rectangle([30, y, 610, y + 100], 14, fill="white"); d.text((60, y + 28), n, font=F(34), fill="black"); d.text((480, y + 28), p, font=F(34), fill="black")
d.line([30, 520, 610, 520], fill="#94a3b8", width=2); d.text((60, 550), "總金額", font=F(38), fill="black"); d.text((440, 550), "$450", font=F(44), fill="#dc2626")
d.rounded_rectangle([60, 640, 580, 720], 16, fill="#2563eb"); d.text((240, 660), "去結帳", font=F(38), fill="white"); save(im, "ui-cart")
print("ok", sorted(os.listdir(OUT)))
