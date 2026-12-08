#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Trợ lý Điều phối Marketing (Marketing Planning & Coordination Agent) — lõi dữ liệu.

Chỉ dùng thư viện chuẩn Python 3.9+. Không lưu khoá API, không gọi mạng.

Nguồn dữ liệu: thư mục workspace chứa 6 tab CSV (đúng 6 tab của file Google Sheets) +
ho-so.json + de-xuat.json + trang-thai.json. Mọi thay đổi vào Kế hoạch / Task / Nhân sự
đi qua ĐỀ XUẤT -> NGƯỜI QUẢN LÝ DUYỆT -> ghi + ghi Lịch sử. Script không có lệnh xoá.
"""
from __future__ import annotations

import argparse
import csv
import datetime as dt
import hashlib
import json
import os
import re
import shutil
import sys
import unicodedata
from collections import defaultdict, OrderedDict

PLUGIN_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# --------------------------------------------------------------------------------------
# Lược đồ 6 tab
# --------------------------------------------------------------------------------------
TT_CHUA, TT_DANG, TT_CHO, TT_CHAN, TT_XONG, TT_TAMDUNG = (
    "Chưa làm", "Đang làm", "Chờ duyệt", "Bị chặn", "Hoàn thành", "Tạm dừng")
TRANG_THAI = [TT_CHUA, TT_DANG, TT_CHO, TT_CHAN, TT_XONG, TT_TAMDUNG]
UU_TIEN = ["Cao", "Trung bình", "Thấp"]
LOAI_DL = ["Thực tế", "Mô phỏng", "Giả định", "Đề xuất", "Quyết định đã duyệt"]

TABS = OrderedDict([
    ("ke-hoach", {
        "file": "01-ke-hoach-thuc-thi.csv", "ten": "01 KẾ HOẠCH THỰC THI", "khoa": "Activity ID",
        "cot": ["Activity ID", "Project ID", "Campaign ID", "Mục tiêu", "Hoạt động", "Đầu ra",
                "Thời hạn", "Nhóm phụ trách", "Trạng thái", "Loại dữ liệu"],
        "sua_duoc": True}),
    ("task", {
        "file": "02-task-management.csv", "ten": "02 TASK MANAGEMENT", "khoa": "Task ID",
        "cot": ["Task ID", "Task Name", "Project ID", "Campaign ID", "Activity ID", "Nhóm công việc",
                "Người phụ trách", "Người duyệt", "Priority", "Start Date", "Deadline", "Dependency",
                "Status", "Output", "Completion Criteria", "Link tài liệu", "Updated At",
                "Mô tả", "Đầu vào", "Lý do bị chặn", "Xác nhận bởi", "Ngày xác nhận", "Mã quyết định",
                "Ngày đánh giá lại", "Loại dữ liệu"],
        "sua_duoc": True}),
    ("nhan-su", {
        "file": "03-nhan-su-nguon-luc.csv", "ten": "03 NHÂN SỰ & NGUỒN LỰC", "khoa": "Employee ID",
        "cot": ["Employee ID", "Tên nhân sự", "Vai trò", "Bộ phận", "Năng lực", "Khối lượng công việc",
                "Số Task đang phụ trách", "Trạng thái làm việc", "Loại dữ liệu"],
        "sua_duoc": True}),
    ("tien-do", {
        "file": "04-tien-do.csv", "ten": "04 TIẾN ĐỘ", "khoa": None,
        "cot": ["Nhóm chỉ số", "Khoá", "Tổng Task", "Hoàn thành", "Đang làm", "Chờ duyệt", "Bị chặn",
                "Quá hạn", "Chưa làm", "Tạm dừng", "Tỷ lệ hoàn thành", "Tính đến ngày"],
        "sua_duoc": False}),
    ("bao-cao", {
        "file": "05-bao-cao-marketing.csv", "ten": "05 BÁO CÁO MARKETING", "khoa": "Report ID",
        "cot": ["Report ID", "Ngày nhận", "Kỳ dữ liệu", "Nguồn", "Loại báo cáo", "Project ID",
                "Campaign ID", "Task ID", "Tên công việc", "Đầu ra", "Trạng thái", "Deadline",
                "Vấn đề cần xử lý", "Link tài liệu", "Chỉ số", "Giá trị", "Giá trị mục tiêu",
                "Đơn vị", "Loại dữ liệu", "Ghi chú"],
        "sua_duoc": False}),
    ("lich-su", {
        "file": "06-lich-su-thay-doi.csv", "ten": "06 LỊCH SỬ THAY ĐỔI", "khoa": "Log ID",
        "cot": ["Log ID", "Ngày cập nhật", "Task ID", "Trường", "Giá trị cũ", "Giá trị mới",
                "Lý do", "Người phê duyệt", "Đề xuất ID", "Trích lời xác nhận"],
        "sua_duoc": False}),
])

TAB_ALIAS = {
    "kehoach": "ke-hoach", "ke-hoach": "ke-hoach", "01": "ke-hoach",
    "task": "task", "02": "task", "tasks": "task",
    "nhansu": "nhan-su", "nhan-su": "nhan-su", "03": "nhan-su",
    "tiendo": "tien-do", "tien-do": "tien-do", "04": "tien-do",
    "baocao": "bao-cao", "bao-cao": "bao-cao", "05": "bao-cao",
    "lichsu": "lich-su", "lich-su": "lich-su", "06": "lich-su",
}

TRUONG_TASK_BAT_BUOC = ["Task ID", "Task Name", "Project ID", "Output", "Completion Criteria"]
# cột do script tự tính/ghi — không đưa vào so sánh khi nhập từ Sheets
COT_TU_TINH = {"task": {"Updated At", "Xác nhận bởi", "Ngày xác nhận"},
               "nhan-su": {"Số Task đang phụ trách"}, "ke-hoach": set()}

DONE_LIKE = (TT_XONG, TT_TAMDUNG)


class LoiDP(Exception):
    """Lỗi nghiệp vụ — in ra và thoát mã 2."""


# --------------------------------------------------------------------------------------
# Tiện ích chung
# --------------------------------------------------------------------------------------
def bo_dau(s: str) -> str:
    s = unicodedata.normalize("NFD", s or "")
    s = "".join(c for c in s if unicodedata.category(c) != "Mn").replace("đ", "d").replace("Đ", "D")
    return s.lower()


def chuan_ten(s: str) -> str:
    return re.sub(r"[^a-z0-9]+", " ", bo_dau(s)).strip()


def chuan_ngay(s):
    """Nhận YYYY-MM-DD hoặc DD/MM/YYYY (hoặc DD-MM-YYYY) → 'YYYY-MM-DD'; rỗng → ''."""
    s = (s or "").strip()
    if not s:
        return ""
    m = re.fullmatch(r"(\d{4})-(\d{1,2})-(\d{1,2})", s)
    if m:
        y, mo, d = map(int, m.groups())
    else:
        m = re.fullmatch(r"(\d{1,2})[/-](\d{1,2})[/-](\d{4})", s)
        if not m:
            raise LoiDP("Ngày không hợp lệ: '%s' (dùng YYYY-MM-DD hoặc DD/MM/YYYY)" % s)
        d, mo, y = map(int, m.groups())
    try:
        return dt.date(y, mo, d).isoformat()
    except ValueError:
        raise LoiDP("Ngày không tồn tại: '%s'" % s)


def ngay(s):
    return dt.date.fromisoformat(s) if s else None


def hom_nay(args=None) -> dt.date:
    v = (getattr(args, "ngay", None) if args else None) or os.environ.get("DP_TODAY")
    return dt.date.fromisoformat(chuan_ngay(v)) if v else dt.date.today()


def tach_id(s: str):
    return [x for x in re.split(r"[,;\s]+", (s or "").strip()) if x]


def bang_md(headers, rows):
    if not rows:
        return "_(không có)_"
    esc = lambda v: str("" if v is None else v).replace("|", "/").replace("\n", " ")
    out = ["| " + " | ".join(headers) + " |", "|" + "|".join(["---"] * len(headers)) + "|"]
    for r in rows:
        out.append("| " + " | ".join(esc(c) for c in r) + " |")
    return "\n".join(out)


def ghi_atomic(path, text):
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8", newline="") as f:
        f.write(text)
    os.replace(tmp, path)


# --------------------------------------------------------------------------------------
# Workspace
# --------------------------------------------------------------------------------------
class Workspace:
    def __init__(self, root):
        self.root = os.path.abspath(root)
        self._cache = {}

    # --- đường dẫn
    def p(self, *a):
        return os.path.join(self.root, *a)

    def ton_tai(self):
        return os.path.isfile(self.p("ho-so.json"))

    def can_ton_tai(self):
        if not self.ton_tai():
            raise LoiDP("Chưa có workspace tại %s. Chạy: dp.py --ws <thư mục> init" % self.root)

    # --- CSV
    def doc(self, tab):
        if tab in self._cache:
            return self._cache[tab]
        info = TABS[tab]
        path = self.p("data", info["file"])
        rows = []
        if os.path.isfile(path):
            with open(path, encoding="utf-8-sig", newline="") as f:
                for r in csv.DictReader(f):
                    rows.append({c: (r.get(c) or "") for c in info["cot"]})
        self._cache[tab] = rows
        return rows

    def luu(self, tab, rows=None):
        info = TABS[tab]
        rows = self._cache[tab] if rows is None else rows
        self._cache[tab] = rows
        os.makedirs(self.p("data"), exist_ok=True)
        path = self.p("data", info["file"])
        tmp = path + ".tmp"
        with open(tmp, "w", encoding="utf-8-sig", newline="") as f:
            w = csv.DictWriter(f, fieldnames=info["cot"], lineterminator="\n")
            w.writeheader()
            for r in rows:
                w.writerow({c: r.get(c, "") for c in info["cot"]})
        os.replace(tmp, path)

    # --- JSON
    def json_doc(self, name, default):
        path = self.p(name)
        if os.path.isfile(path):
            with open(path, encoding="utf-8") as f:
                return json.load(f)
        return default

    def json_luu(self, name, data):
        ghi_atomic(self.p(name), json.dumps(data, ensure_ascii=False, indent=2) + "\n")

    def ho_so(self):
        return self.json_doc("ho-so.json", {})

    def de_xuat(self):
        return self.json_doc("de-xuat.json", [])

    def tasks(self):
        return self.doc("task")

    def task_map(self):
        return {t["Task ID"]: t for t in self.tasks()}


def lay_ws(args) -> Workspace:
    root = args.ws or os.environ.get("DIEU_PHOI_WS") or "dieu-phoi-workspace"
    return Workspace(root)


# --------------------------------------------------------------------------------------
# Đồ thị phụ thuộc
# --------------------------------------------------------------------------------------
def do_thi(tasks):
    """trả (deps, nguoc): deps[id] = [id...] (chỉ id tồn tại), nguoc[id] = [task phụ thuộc vào id]."""
    ids = {t["Task ID"] for t in tasks}
    deps = {t["Task ID"]: [d for d in tach_id(t["Dependency"]) if d in ids] for t in tasks}
    nguoc = defaultdict(list)
    for k, ds in deps.items():
        for d in ds:
            nguoc[d].append(k)
    return deps, nguoc


def phia_sau(task_id, nguoc):
    seen, st = [], [task_id]
    while st:
        x = st.pop()
        for y in nguoc.get(x, []):
            if y not in seen:
                seen.append(y)
                st.append(y)
    return seen


def co_vong(deps):
    """trả danh sách vòng phụ thuộc (mỗi vòng là list id)."""
    trang_thai, vong, stack = {}, [], []

    def dfs(u):
        trang_thai[u] = 1
        stack.append(u)
        for v in deps.get(u, []):
            if trang_thai.get(v) == 1:
                vong.append(stack[stack.index(v):] + [v])
            elif trang_thai.get(v) is None:
                dfs(v)
        stack.pop()
        trang_thai[u] = 2

    for u in deps:
        if trang_thai.get(u) is None:
            dfs(u)
    return vong


def la_mo(t):
    return t["Status"] not in DONE_LIKE


def qua_han(t, today):
    d = ngay(t["Deadline"])
    return bool(d and d < today and t["Status"] not in DONE_LIKE)


# --------------------------------------------------------------------------------------
# init / seed / ho-so
# --------------------------------------------------------------------------------------
def khoi_tao(ws: Workspace, ten=""):
    os.makedirs(ws.p("data"), exist_ok=True)
    for sub in ("bao-cao", "nhap", "sheets-out", "tai-lieu"):
        os.makedirs(ws.p(sub), exist_ok=True)
    if not ws.ton_tai():
        ws.json_luu("ho-so.json", {"ten_du_an": {"gia_tri": ten, "loai": "Thực tế", "nguon": "người dùng"} if ten else {}})
    for tab in TABS:
        if not os.path.isfile(ws.p("data", TABS[tab]["file"])):
            ws.luu(tab, [])
    if not os.path.isfile(ws.p("de-xuat.json")):
        ws.json_luu("de-xuat.json", [])
    if not os.path.isfile(ws.p("trang-thai.json")):
        ws.json_luu("trang-thai.json", {"phien": []})
    return ws


def nap_mau(ws: Workspace, ten_mau, ghi_de=False):
    src = os.path.join(PLUGIN_ROOT, "templates", "demo", ten_mau)
    if not os.path.isdir(src):
        ds = sorted(os.listdir(os.path.join(PLUGIN_ROOT, "templates", "demo")))
        raise LoiDP("Không có bộ mẫu '%s'. Hiện có: %s" % (ten_mau, ", ".join(ds)))
    khoi_tao(ws)
    if (ws.doc("task") or ws.doc("ke-hoach")) and not ghi_de:
        raise LoiDP("Workspace đã có dữ liệu. Dùng --ghi-de nếu chắc chắn (dữ liệu cũ bị thay).")
    for tab, info in TABS.items():
        f = os.path.join(src, info["file"])
        if os.path.isfile(f):
            shutil.copyfile(f, ws.p("data", info["file"]))
    ws._cache.clear()
    hs = os.path.join(src, "ho-so.json")
    if os.path.isfile(hs):
        shutil.copyfile(hs, ws.p("ho-so.json"))
    ws.json_luu("de-xuat.json", [])
    lam_moi_nhan_su(ws)
    return len(ws.doc("task"))


def cmd_ho_so(ws, args):
    ws.can_ton_tai()
    hs = ws.ho_so()
    if args.hanh == "xem":
        if not hs:
            return "Hồ sơ trống."
        rows = [[k, v.get("gia_tri", ""), v.get("loai", ""), v.get("nguon", ""), v.get("ghi_chu", "")]
                for k, v in hs.items()]
        return bang_md(["Khoá", "Giá trị", "Loại dữ liệu", "Nguồn", "Ghi chú"], rows)
    # đặt
    if not args.nguon:
        raise LoiDP("Thiếu --nguon (thông tin này lấy từ đâu: lời người dùng, file, link).")
    if args.loai not in LOAI_DL:
        raise LoiDP("--loai phải thuộc: " + ", ".join(LOAI_DL))
    today = hom_nay(args).isoformat()
    out = []
    for kv in args.dat:
        if "=" not in kv:
            raise LoiDP("Dùng dạng khoá=giá trị: %s" % kv)
        k, v = kv.split("=", 1)
        k = k.strip()
        cu = hs.get(k)
        if cu and cu.get("gia_tri") not in ("", None, v) and not args.nguoi_duyet:
            raise LoiDP("'%s' đã có giá trị '%s'. Đổi giá trị cần --nguoi-duyet (rule: không tự đổi ngân sách/KPI/mục tiêu)." % (k, cu["gia_tri"]))
        hs[k] = {"gia_tri": v, "loai": args.loai, "nguon": args.nguon, "cap_nhat": today}
        ghi_lich_su(ws, today, "HO-SO", k, (cu or {}).get("gia_tri", ""), v,
                    args.ly_do or "Cập nhật hồ sơ", args.nguoi_duyet or "(nhập mới)", "", args.trich or "")
        out.append("Đã ghi %s = %s (%s)" % (k, v, args.loai))
    ws.json_luu("ho-so.json", hs)
    return "\n".join(out)


CAC_MUC_DAU_VAO = [
    ("Mục tiêu kinh doanh/Marketing", lambda ws, hs: bool(hs.get("muc_tieu", {}).get("gia_tri"))),
    ("KPI", lambda ws, hs: bool(hs.get("kpi", {}).get("gia_tri"))),
    ("Ngân sách đã duyệt", lambda ws, hs: bool(hs.get("ngan_sach_duyet", {}).get("gia_tri"))),
    ("Timeline (bắt đầu–kết thúc)", lambda ws, hs: bool(hs.get("timeline_bat_dau", {}).get("gia_tri") and hs.get("timeline_ket_thuc", {}).get("gia_tri"))),
    ("Marketing Plan (file/link trong hồ sơ)", lambda ws, hs: bool(hs.get("marketing_plan", {}).get("gia_tri"))),
    ("Nhân sự & nguồn lực (Tab 03)", lambda ws, hs: bool(ws.doc("nhan-su"))),
]


def dau_vao(ws):
    """Danh sách đầu vào đã có/thiếu (không tự điền)."""
    hs = ws.ho_so()
    res = []
    for ten, fn in CAC_MUC_DAU_VAO:
        res.append((ten, fn(ws, hs)))
    nguon = {r["Nguồn"] for r in ws.doc("bao-cao")}
    for ag, kws in (("Research", ("research", "nghien cuu")), ("Content", ("content", "noi dung")), ("Ads", ("ads", "quang cao"))):
        res.append(("Đầu ra Agent %s (Tab 05)" % ag, any(k in bo_dau(n) for n in nguon for k in kws)))
    res.append(("Hoạt động trong Execution Plan (Tab 01)", bool(ws.doc("ke-hoach"))))
    return res


# --------------------------------------------------------------------------------------
# Lịch sử + trạng thái phiên
# --------------------------------------------------------------------------------------
def ghi_lich_su(ws, ngay_s, doi_tuong, truong, cu, moi, ly_do, nguoi, de_xuat_id="", trich=""):
    rows = ws.doc("lich-su")
    n = len(rows) + 1
    rows.append({"Log ID": "LS-%04d" % n, "Ngày cập nhật": ngay_s, "Task ID": doi_tuong, "Trường": truong,
                 "Giá trị cũ": cu, "Giá trị mới": moi, "Lý do": ly_do, "Người phê duyệt": nguoi,
                 "Đề xuất ID": de_xuat_id, "Trích lời xác nhận": trich})
    ws.luu("lich-su", rows)


def ghi_phien(ws, ghi_chu, today):
    tt = ws.json_doc("trang-thai.json", {"phien": []})
    tt["phien"].append({"ngay": today.isoformat(), "ghi_chu": ghi_chu})
    ws.json_luu("trang-thai.json", tt)
    with open(ws.p("nhat-ky-phien.md"), "a", encoding="utf-8") as f:
        f.write("- %s — %s\n" % (today.isoformat(), ghi_chu))


def lam_moi_nhan_su(ws):
    """Cột 'Số Task đang phụ trách' là dữ liệu suy ra từ Tab 02 → tính lại (không cần duyệt)."""
    dem = defaultdict(int)
    for t in ws.tasks():
        if la_mo(t) and t["Người phụ trách"]:
            dem[chuan_ten(t["Người phụ trách"])] += 1
    rows = ws.doc("nhan-su")
    chg = False
    for r in rows:
        v = str(dem.get(chuan_ten(r["Tên nhân sự"]), 0))
        if r["Số Task đang phụ trách"] != v:
            r["Số Task đang phụ trách"] = v
            chg = True
    if chg:
        ws.luu("nhan-su", rows)


# --------------------------------------------------------------------------------------
# Kiểm tra chất lượng dữ liệu (Module 01, 02)
# --------------------------------------------------------------------------------------
def kiem_tra(ws, today=None):
    """trả list (muc_do, ma, doi_tuong, mo_ta). Không sửa gì."""
    f = []
    add = lambda m, c, o, d: f.append((m, c, o, d))
    tasks, kh, ns = ws.tasks(), ws.doc("ke-hoach"), ws.doc("nhan-su")
    deps, nguoc = do_thi(tasks)
    tm = {t["Task ID"]: t for t in tasks}
    ten_ns = {chuan_ten(r["Tên nhân sự"]) for r in ns}
    ids_kh = {a["Activity ID"] for a in kh}
    ns_by = {chuan_ten(r["Tên nhân sự"]): r for r in ns}

    seen_name = defaultdict(list)
    for t in tasks:
        tid = t["Task ID"]
        seen_name[(chuan_ten(t["Task Name"]), t["Project ID"], t["Campaign ID"])].append(tid)
        if not t["Output"].strip() or not t["Completion Criteria"].strip():
            add("LỖI", "THIEU_DAU_RA", tid, "Thiếu Output hoặc Completion Criteria — Task phải có đầu ra kiểm tra được.")
        if not t["Người phụ trách"].strip():
            add("THIẾU", "CHUA_CO_NGUOI", tid, "Chưa có người phụ trách (cần quản lý chỉ định; Agent không tự đặt).")
        elif ns and chuan_ten(t["Người phụ trách"]) not in ten_ns:
            add("LỖI", "NGUOI_LA", tid, "Người phụ trách '%s' không có trong Tab 03." % t["Người phụ trách"])
        if not t["Deadline"].strip():
            add("THIẾU", "THIEU_DEADLINE", tid, "Chưa có Deadline (Agent không tự đặt).")
        if t["Status"] not in TRANG_THAI:
            add("LỖI", "TRANG_THAI_LA", tid, "Status '%s' không thuộc 6 trạng thái chuẩn." % t["Status"])
        if t["Priority"] and t["Priority"] not in UU_TIEN:
            add("CẢNH BÁO", "UU_TIEN_LA", tid, "Priority '%s' không thuộc %s." % (t["Priority"], "/".join(UU_TIEN)))
        if t["Activity ID"] and t["Activity ID"] not in ids_kh:
            add("LỖI", "HOAT_DONG_KHONG_CO", tid, "Activity ID '%s' không có ở Tab 01." % t["Activity ID"])
        for d in tach_id(t["Dependency"]):
            if d not in tm:
                add("LỖI", "DEP_KHONG_TON_TAI", tid, "Dependency '%s' không có trong Tab 02." % d)
            elif d == tid:
                add("LỖI", "DEP_TU_THAM_CHIEU", tid, "Task phụ thuộc chính nó.")
            else:
                dd, td = ngay(tm[d]["Deadline"]), ngay(t["Deadline"])
                if dd and td and td < dd:
                    add("CẢNH BÁO", "DEP_DEADLINE_SAU", tid, "Deadline %s sớm hơn Deadline của %s (%s) mà nó phụ thuộc." % (t["Deadline"], d, tm[d]["Deadline"]))
        if t["Status"] == TT_XONG:
            if not t["Link tài liệu"].strip():
                add("LỖI", "XONG_THIEU_BANG_CHUNG", tid, "Đã 'Hoàn thành' nhưng chưa có Link tài liệu (đầu ra kiểm chứng).")
            if not t["Xác nhận bởi"].strip():
                add("LỖI", "XONG_CHUA_DUYET", tid, "Đã 'Hoàn thành' nhưng chưa có người xác nhận.")
            for d in tach_id(t["Dependency"]):
                if d in tm and tm[d]["Status"] != TT_XONG:
                    add("CẢNH BÁO", "XONG_DEP_CHUA_XONG", tid, "Hoàn thành khi %s chưa hoàn thành (%s)." % (d, tm[d]["Status"]))
        if t["Status"] == TT_CHO and not t["Người duyệt"].strip():
            add("THIẾU", "CHO_DUYET_KHONG_NGUOI_DUYET", tid, "Đang 'Chờ duyệt' nhưng chưa có Người duyệt.")
        if t["Status"] == TT_CHAN and not t["Lý do bị chặn"].strip():
            add("THIẾU", "CHAN_KHONG_LY_DO", tid, "Bị chặn nhưng chưa ghi lý do.")
        if t["Status"] == TT_DANG:
            cho = [d for d in tach_id(t["Dependency"]) if d in tm and tm[d]["Status"] not in (TT_XONG, TT_CHO)]
            if cho:
                add("CẢNH BÁO", "DANG_LAM_DEP_CHUA_XONG", tid, "Đang làm khi chưa có đầu ra của %s." % ", ".join(cho))
    for key, ids in seen_name.items():
        if key[0] and len(ids) > 1:
            add("CẢNH BÁO", "TRUNG_TASK", "/".join(ids), "Tên Task trùng nhau trong cùng Project/Campaign.")
    for v in co_vong(deps):
        add("LỖI", "DEP_VONG", "→".join(v), "Vòng phụ thuộc — không thể triển khai theo thứ tự.")
    # kế hoạch
    for a in kh:
        aid = a["Activity ID"]
        if not a["Đầu ra"].strip():
            add("LỖI", "HOAT_DONG_THIEU_DAU_RA", aid, "Hoạt động chưa có Đầu ra.")
        con = [t for t in tasks if t["Activity ID"] == aid]
        if not con:
            add("THIẾU", "HOAT_DONG_CHUA_CO_TASK", aid, "Hoạt động chưa được phân rã thành Task.")
        th = ngay(a["Thời hạn"])
        if th:
            muon = [t["Task ID"] for t in con if ngay(t["Deadline"]) and ngay(t["Deadline"]) > th]
            if muon:
                add("CẢNH BÁO", "TASK_VUOT_THOI_HAN_HOAT_DONG", aid, "Task %s có Deadline sau Thời hạn hoạt động %s — kế hoạch có thể chưa khả thi." % (", ".join(muon), a["Thời hạn"]))
        elif not a["Thời hạn"].strip():
            add("THIẾU", "HOAT_DONG_THIEU_THOI_HAN", aid, "Hoạt động chưa có Thời hạn.")
    # quá tải
    dem = defaultdict(int)
    for t in tasks:
        if la_mo(t) and t["Người phụ trách"]:
            dem[chuan_ten(t["Người phụ trách"])] += 1
    for k, n in dem.items():
        r = ns_by.get(k)
        if r:
            m = re.search(r"\d+", r["Khối lượng công việc"] or "")
            if m and n > int(m.group()):
                add("CẢNH BÁO", "QUA_TAI", r["Tên nhân sự"], "Đang giữ %d Task mở, khối lượng khai báo %s." % (n, r["Khối lượng công việc"]))
    return f


def in_kiem_tra(f):
    if not f:
        return "Không phát hiện vấn đề dữ liệu."
    order = {"LỖI": 0, "CẢNH BÁO": 1, "THIẾU": 2}
    f = sorted(f, key=lambda x: (order.get(x[0], 9), x[1], x[2]))
    return bang_md(["Mức", "Mã", "Đối tượng", "Mô tả"], f)


# --------------------------------------------------------------------------------------
# Liệt kê / lọc
# --------------------------------------------------------------------------------------
def loc_task(ws, nguoi=None, chien_dich=None, nhom=None, trang_thai=None, du_an=None):
    out = []
    for t in ws.tasks():
        if nguoi and chuan_ten(nguoi) not in chuan_ten(t["Người phụ trách"]):
            continue
        if chien_dich and chien_dich.lower() != t["Campaign ID"].lower():
            continue
        if du_an and du_an.lower() != t["Project ID"].lower():
            continue
        if nhom and chuan_ten(nhom) not in chuan_ten(t["Nhóm công việc"]):
            continue
        if trang_thai and chuan_ten(trang_thai) != chuan_ten(t["Status"]):
            continue
        out.append(t)
    return out


def bang_task(ts):
    return bang_md(["Task ID", "Tên", "Nhóm", "Người", "Deadline", "Status", "Phụ thuộc"],
                   [[t["Task ID"], t["Task Name"], t["Nhóm công việc"], t["Người phụ trách"] or "—",
                     t["Deadline"] or "—", t["Status"], t["Dependency"] or "—"] for t in ts])


# --------------------------------------------------------------------------------------
# Quá hạn / sắp đến hạn / chờ duyệt / bị chặn (Module 03)
# --------------------------------------------------------------------------------------
def phan_loai_han(ws, today, sap_han=3):
    ts = ws.tasks()
    _, nguoc = do_thi(ts)
    res = {"qua_han": [], "sap_han": [], "cho_duyet": [], "bi_chan": [], "khong_deadline": []}
    for t in ts:
        d = ngay(t["Deadline"])
        if t["Status"] in DONE_LIKE:
            continue
        if d and d < today:
            res["qua_han"].append((t, (today - d).days))
        elif d and (d - today).days <= sap_han:
            res["sap_han"].append((t, (d - today).days))
        if t["Status"] == TT_CHO:
            res["cho_duyet"].append(t)
        if t["Status"] == TT_CHAN:
            res["bi_chan"].append(t)
        if not d:
            res["khong_deadline"].append(t)
    for k in ("qua_han", "sap_han"):
        res[k].sort(key=lambda x: x[0]["Deadline"])
    return res, nguoc


def in_han(ws, today, sap_han=3):
    r, nguoc = phan_loai_han(ws, today, sap_han)
    n_sau = lambda t: len([x for x in phia_sau(t["Task ID"], nguoc) if ws.task_map()[x]["Status"] not in DONE_LIKE])
    out = ["## Kiểm tra quá hạn — tính đến %s (nguồn: Tab 02)" % today.isoformat(), ""]
    out += ["### Quá hạn (%d)" % len(r["qua_han"]),
            bang_md(["Task ID", "Tên", "Người", "Deadline", "Trễ (ngày)", "Status", "Task phía sau bị ảnh hưởng"],
                    [[t["Task ID"], t["Task Name"], t["Người phụ trách"] or "—", t["Deadline"], n, t["Status"], n_sau(t)] for t, n in r["qua_han"]]), ""]
    out += ["### Sắp đến hạn ≤%d ngày (%d)" % (sap_han, len(r["sap_han"])),
            bang_md(["Task ID", "Tên", "Người", "Deadline", "Còn (ngày)", "Status"],
                    [[t["Task ID"], t["Task Name"], t["Người phụ trách"] or "—", t["Deadline"], n, t["Status"]] for t, n in r["sap_han"]]), ""]
    out += ["### Chờ duyệt (%d)" % len(r["cho_duyet"]),
            bang_md(["Task ID", "Tên", "Người duyệt", "Deadline", "Link"],
                    [[t["Task ID"], t["Task Name"], t["Người duyệt"] or "(chưa có)", t["Deadline"] or "—", t["Link tài liệu"] or "(chưa có link)"] for t in r["cho_duyet"]]), ""]
    out += ["### Bị chặn (%d)" % len(r["bi_chan"]),
            bang_md(["Task ID", "Tên", "Lý do đã ghi", "Task phía sau"],
                    [[t["Task ID"], t["Task Name"], t["Lý do bị chặn"] or "(chưa ghi)", n_sau(t)] for t in r["bi_chan"]]), ""]
    out += ["### Chưa có Deadline (%d) — không tự đặt, cần quản lý xác nhận" % len(r["khong_deadline"]),
            bang_md(["Task ID", "Tên", "Người", "Status"],
                    [[t["Task ID"], t["Task Name"], t["Người phụ trách"] or "—", t["Status"]] for t in r["khong_deadline"]])]
    return "\n".join(out)


# --------------------------------------------------------------------------------------
# Điều phối: điểm nghẽn + ảnh hưởng dây chuyền (Module 04)
# --------------------------------------------------------------------------------------
def phan_tich_nghen(ws, today):
    """trả list dict đã sắp theo mức ảnh hưởng giảm dần."""
    ts = ws.tasks()
    tm = {t["Task ID"]: t for t in ts}
    deps, nguoc = do_thi(ts)
    kh = {a["Activity ID"]: a for a in ws.doc("ke-hoach")}

    def chua_xong(i):
        return tm[i]["Status"] != TT_XONG and tm[i]["Status"] != TT_TAMDUNG

    def goc(tid, seen=None):
        seen = seen or set()
        if tid in seen:
            return []
        seen.add(tid)
        up = [d for d in deps[tid] if chua_xong(d)]
        if not up:
            return [tid]
        r = []
        for d in up:
            r += goc(d, seen)
        return list(dict.fromkeys(r))

    van_de = {}
    for t in ts:
        if t["Status"] in DONE_LIKE:
            continue
        tid = t["Task ID"]
        if t["Status"] == TT_CHAN or qua_han(t, today) or t["Status"] == TT_CHO or not t["Người phụ trách"].strip():
            van_de[tid] = True
    roots = []
    for tid in van_de:
        for g in goc(tid):
            if g not in roots:
                roots.append(g)
    rows = []
    for tid in list(dict.fromkeys(list(van_de) + roots)):
        t = tm[tid]
        sau = [x for x in phia_sau(tid, nguoc) if chua_xong(x)]
        dls = sorted(tm[x]["Deadline"] for x in sau if tm[x]["Deadline"])
        hd = sorted({tm[x]["Activity ID"] for x in sau + [tid] if tm[x]["Activity ID"]})
        chien_dich = sorted({tm[x]["Campaign ID"] for x in sau + [tid] if tm[x]["Campaign ID"]})
        vde = []
        if t["Status"] == TT_CHAN:
            vde.append(("Đã ghi nhận: " + t["Lý do bị chặn"]) if t["Lý do bị chặn"].strip()
                       else "Bị chặn nhưng chưa ghi lý do — cần hỏi người phụ trách")
        if qua_han(t, today):
            vde.append("Quá hạn %d ngày (Deadline %s)" % ((today - ngay(t["Deadline"])).days, t["Deadline"]))
        if t["Status"] == TT_CHO:
            vde.append("Chờ duyệt" + ("" if t["Link tài liệu"].strip() else " — chưa có link đầu ra"))
        if not t["Người phụ trách"].strip():
            vde.append("Chưa có người phụ trách")
        up = [d for d in deps[tid] if chua_xong(d)]
        if up and not vde:
            vde.append("Giả thuyết: chờ " + ", ".join("%s (%s)" % (d, tm[d]["Status"]) for d in up))
        elif up:
            vde.append("Giả thuyết: còn chờ " + ", ".join("%s (%s)" % (d, tm[d]["Status"]) for d in up))
        if not vde:
            vde.append("Đầu nguồn của chuỗi bị ảnh hưởng (chưa xong)")
        # việc tiếp theo
        tiep = []
        if t["Status"] == TT_CHAN:
            tiep.append("Xác nhận và gỡ chặn: " + (t["Lý do bị chặn"].strip() or "hỏi người phụ trách lý do"))
        if t["Status"] == TT_CHO:
            tiep.append("Người duyệt xem đầu ra và quyết định")
        if qua_han(t, today):
            tiep.append("Người phụ trách báo ngày hoàn thành mới (Agent không tự đặt)")
        if not t["Người phụ trách"].strip():
            tiep.append("Quản lý chỉ định người phụ trách")
        if up and not tiep:
            tiep.append("Xử lý %s trước" % ", ".join(up))
        if not tiep:
            tiep.append("Giữ tiến độ")
        rows.append({
            "id": tid, "status": t["Status"], "van_de": "; ".join(vde),
            "sau": sau, "so_sau": len(sau), "han_som_nhat": dls[0] if dls else "",
            "hoat_dong": hd, "chien_dich": chien_dich,
            "tiep": "; ".join(tiep), "xac_nhan": t["Người duyệt"] or "Người quản lý",
            "dau_nguon": tid in roots, "ten": t["Task Name"],
            "nhom": t["Nhóm công việc"],
        })
    rows.sort(key=lambda r: (-r["so_sau"], not r["dau_nguon"], r["han_som_nhat"] or "9999", r["id"]))
    return rows


def in_dieu_phoi(ws, today):
    rows = phan_tich_nghen(ws, today)
    if not rows:
        return "Không phát hiện điểm nghẽn: không có Task bị chặn, quá hạn, chờ duyệt hay thiếu người nhận."
    out = ["## Điều phối — điểm nghẽn & ảnh hưởng dây chuyền (tính đến %s)" % today.isoformat(), "",
           "_Nguồn: Tab 02 + Tab 01. Nguyên nhân 'Đã ghi nhận' lấy từ cột Lý do bị chặn; 'Giả thuyết' do Agent suy ra từ phụ thuộc, chưa xác minh._", "",
           bang_md(["Task ID", "Trạng thái", "Vấn đề", "Ảnh hưởng", "Việc tiếp theo", "Người cần xác nhận"],
                   [[r["id"] + (" ⟵ đầu nguồn" if r["dau_nguon"] and r["so_sau"] else ""), r["status"], r["van_de"],
                     ("%d Task phía sau (%s)%s" % (r["so_sau"], ", ".join(r["sau"]),
                      "; Deadline sớm nhất phía sau %s" % r["han_som_nhat"] if r["han_som_nhat"] else "")) if r["so_sau"] else "Không có Task phía sau",
                     r["tiep"], r["xac_nhan"]] for r in rows]), ""]
    chains = [r for r in rows if r["dau_nguon"] and r["so_sau"]]
    if chains:
        out.append("### Chuỗi ảnh hưởng chính (Agent suy ra từ Dependency, theo tầng)")
        tm = ws.task_map()
        deps, _ = do_thi(ws.tasks())
        for r in chains[:3]:
            tang = {}

            def sau_tang(x, r=r, tang=tang):
                if x == r["id"]:
                    return 0
                if x in tang:
                    return tang[x]
                ds = [d for d in deps[x] if d == r["id"] or d in r["sau"]]
                tang[x] = 1 + max([sau_tang(d) for d in ds] + [0]) if ds else 1
                return tang[x]
            for x in r["sau"]:
                sau_tang(x)
            theo = defaultdict(list)
            for x, n in tang.items():
                theo[n].append(x)
            camp = (" → Chiến dịch " + ", ".join(r["chien_dich"]) + " có nguy cơ lệch Timeline") if r["chien_dich"] else ""
            out.append("- **%s** (%s)%s" % (r["id"], tm[r["id"]]["Task Name"], camp))
            for n in sorted(theo):
                out.append("  - Tầng %d: %s" % (n, ", ".join(sorted(theo[n]))))
        out.append("")
    out += ["### Đề xuất thứ tự ưu tiên (đề xuất — cần quản lý duyệt)"]
    for i, r in enumerate(rows[:5], 1):
        out.append("%d. %s — %s" % (i, r["id"], r["tiep"]))
    out += ["", "_Muốn dời Deadline/đổi người: dùng `dp.py thay-doi …` để tạo đề xuất; Agent không tự cập nhật._"]
    return "\n".join(out)


# --------------------------------------------------------------------------------------
# Tiến độ (Tab 04 — bảng suy ra, tính lại từ Tab 02)
# --------------------------------------------------------------------------------------
def tinh_tien_do(ws, today):
    ts = ws.tasks()
    rows = []

    def dong(nhom, khoa, sub):
        c = lambda s: sum(1 for t in sub if t["Status"] == s)
        qh = sum(1 for t in sub if qua_han(t, today))
        tong = len(sub)
        pct = ("%d%%" % round(100 * c(TT_XONG) / tong)) if tong else ""
        return {"Nhóm chỉ số": nhom, "Khoá": khoa, "Tổng Task": tong, "Hoàn thành": c(TT_XONG), "Đang làm": c(TT_DANG),
                "Chờ duyệt": c(TT_CHO), "Bị chặn": c(TT_CHAN), "Quá hạn": qh, "Chưa làm": c(TT_CHUA),
                "Tạm dừng": c(TT_TAMDUNG), "Tỷ lệ hoàn thành": pct, "Tính đến ngày": today.isoformat()}

    rows.append(dong("Tổng", "Toàn bộ", ts))
    for nhom, col, ten in (("Nhân sự", "Người phụ trách", "—"), ("Nhóm công việc", "Nhóm công việc", "—"),
                           ("Chiến dịch", "Campaign ID", "—")):
        keys = sorted({t[col] or "(chưa có)" for t in ts})
        for k in keys:
            rows.append(dong(nhom, k, [t for t in ts if (t[col] or "(chưa có)") == k]))
    return rows


def in_tien_do(rows):
    cols = ["Nhóm chỉ số", "Khoá", "Tổng Task", "Hoàn thành", "Đang làm", "Chờ duyệt", "Bị chặn", "Quá hạn", "Chưa làm", "Tạm dừng", "Tỷ lệ hoàn thành"]
    return bang_md(cols, [[r[c] for c in cols] for r in rows])


# --------------------------------------------------------------------------------------
# Timeline hoạt động theo tuần (Module 01)
# --------------------------------------------------------------------------------------
def timeline(ws):
    kh, ts = ws.doc("ke-hoach"), ws.tasks()
    if not kh and not ts:
        return "Chưa có kế hoạch."
    mon = lambda d: d - dt.timedelta(days=d.weekday())
    nhom = defaultdict(list)
    for t in ts:
        nhom[t["Activity ID"]].append(t)
    dong, tat_ca = [], []
    for a in kh:
        con = nhom.get(a["Activity ID"], [])
        mốc = [d for t in con for d in (ngay(t["Start Date"]), ngay(t["Deadline"])) if d]
        th = ngay(a["Thời hạn"])
        if th:
            mốc.append(th)
        dong.append((a, con, min(mốc) if mốc else None, max(mốc) if mốc else None, th))
        tat_ca += mốc
    if not tat_ca:
        return "Chưa có ngày nào (Start/Deadline/Thời hạn) để vẽ timeline. Agent không tự đặt ngày."
    t0, t1 = mon(min(tat_ca)), mon(max(tat_ca))
    tuan = []
    d = t0
    while d <= t1:
        tuan.append(d)
        d += dt.timedelta(days=7)
    out = ["## Marketing Activity Timeline (theo tuần, tuần bắt đầu thứ Hai)", "",
           "Ký hiệu: █ khoảng thực hiện (từ Start/Deadline sớm nhất đến muộn nhất của Task) · ◆ Thời hạn hoạt động · · không có việc", ""]
    head = "| Hoạt động | Nhóm | " + " | ".join(w.strftime("%d/%m") for w in tuan) + " | Mốc hoàn thành | Task |"
    out += [head, "|" + "|".join(["---"] * (len(tuan) + 4)) + "|"]
    for a, con, lo, hi, th in dong:
        cells = []
        for w in tuan:
            we = w + dt.timedelta(days=6)
            c = "·"
            if lo and hi and not (hi < w or lo > we):
                c = "█"
            if th and w <= th <= we:
                c = "◆" if c == "·" else "█◆"
            cells.append(c)
        out.append("| %s %s | %s | %s | %s | %d |" % (a["Activity ID"], a["Hoạt động"], a["Nhóm phụ trách"] or "—", " | ".join(cells),
                                                   a["Thời hạn"] or "chưa có", len(con)))
    sin = [t["Task ID"] for t in ts if not t["Deadline"]]
    if sin:
        out += ["", "Task chưa có Deadline (không vẽ được): " + ", ".join(sin)]
    return "\n".join(out)


# --------------------------------------------------------------------------------------
# Đề xuất → Duyệt → Ghi (kiểm soát phê duyệt)
# --------------------------------------------------------------------------------------
def tao_de_xuat(ws, ops, ly_do, nguon, today):
    ds = ws.de_xuat()
    pid = "PD-%04d" % (len(ds) + 1)
    ds.append({"id": pid, "tao_luc": today.isoformat(), "ly_do": ly_do, "nguon": nguon, "ops": ops,
               "trang_thai": "Chờ duyệt"})
    ws.json_luu("de-xuat.json", ds)
    return pid


def chuan_hoa_truong(tab, fields):
    cot = TABS[tab]["cot"]
    out = {}
    for k, v in fields.items():
        if k not in cot:
            raise LoiDP("Trường '%s' không có ở tab %s. Hợp lệ: %s" % (k, TABS[tab]["ten"], ", ".join(cot)))
        v = (v or "").strip()
        if k in ("Start Date", "Deadline", "Thời hạn", "Ngày xác nhận", "Ngày đánh giá lại") and v:
            v = chuan_ngay(v)
        out[k] = v
    return out


def parse_set(pairs):
    out = {}
    for kv in pairs or []:
        if "=" not in kv:
            raise LoiDP("Dùng dạng 'Trường=giá trị': %s" % kv)
        k, v = kv.split("=", 1)
        out[k.strip()] = v
    return out


def ap_dung_ops(ws, de_xuat, nguoi_duyet, trich, today):
    """Áp dụng nguyên tử: kiểm tra hết rồi mới ghi. Trả list dòng mô tả."""
    import copy
    mem = {tab: copy.deepcopy(ws.doc(tab)) for tab in ("ke-hoach", "task", "nhan-su")}
    ns_ten = lambda: {chuan_ten(r["Tên nhân sự"]) for r in mem["nhan-su"]}
    nhat_ky, canh_bao = [], []
    today_s = today.isoformat()

    for op in de_xuat["ops"]:
        tab, key = op["tab"], op["key"]
        info = TABS[tab]
        fields = chuan_hoa_truong(tab, op.get("fields", {}))
        kcol = info["khoa"]
        rows = mem[tab]
        cur = next((r for r in rows if r[kcol] == key), None)
        if op["op"] == "them":
            if cur:
                raise LoiDP("%s '%s' đã tồn tại — không thêm trùng." % (kcol, key))
            moi = {c: "" for c in info["cot"]}
            moi.update(fields)
            moi[kcol] = key
            if tab == "task":
                for b in TRUONG_TASK_BAT_BUOC:
                    if not (moi[b] or "").strip():
                        raise LoiDP("Task %s thiếu trường bắt buộc '%s'." % (key, b))
                moi["Status"] = moi["Status"] or TT_CHUA
                if moi["Status"] not in (TT_CHUA, TT_TAMDUNG):
                    raise LoiDP("Task mới phải bắt đầu ở 'Chưa làm' (hoặc 'Tạm dừng'), không tạo sẵn '%s'." % moi["Status"])
                moi["Updated At"] = today_s
            if tab == "ke-hoach":
                moi["Trạng thái"] = moi["Trạng thái"] or TT_CHUA
                for b in ("Project ID", "Hoạt động", "Đầu ra"):
                    if not moi[b].strip():
                        raise LoiDP("Hoạt động %s thiếu '%s'." % (key, b))
            if tab == "nhan-su":
                if not moi["Tên nhân sự"].strip():
                    raise LoiDP("Nhân sự %s thiếu tên (Agent không tự đặt nhân sự)." % key)
            if "Loại dữ liệu" in moi and not moi["Loại dữ liệu"]:
                moi["Loại dữ liệu"] = "Quyết định đã duyệt"
            if moi.get("Loại dữ liệu") and moi["Loại dữ liệu"] not in LOAI_DL:
                raise LoiDP("Loại dữ liệu phải thuộc: " + ", ".join(LOAI_DL))
            rows.append(moi)
            nhat_ky.append((key, "(tạo mới)", "", "; ".join("%s=%s" % (k, v) for k, v in fields.items() if v)))
        elif op["op"] == "sua":
            if not cur:
                raise LoiDP("Không có %s '%s' để sửa." % (kcol, key))
            for k, v in fields.items():
                if k == kcol:
                    raise LoiDP("Không đổi khoá chính %s." % kcol)
                if cur[k] == v:
                    continue
                if tab == "task" and k == "Status":
                    kiem_tra_chuyen_trang_thai(cur, v, fields, nguoi_duyet, mem, canh_bao, today_s)
                nhat_ky.append((key, k, cur[k], v))
                cur[k] = v
            if tab == "task":
                if cur["Status"] != TT_XONG and (cur["Xác nhận bởi"] or cur["Ngày xác nhận"]) and "Status" in fields:
                    nhat_ky.append((key, "Xác nhận bởi", cur["Xác nhận bởi"], ""))
                    cur["Xác nhận bởi"], cur["Ngày xác nhận"] = "", ""
                cur["Updated At"] = today_s
        else:
            raise LoiDP("Thao tác lạ: %s" % op["op"])
        if tab == "task":
            t = next(r for r in rows if r[kcol] == key)
            if t["Status"] not in TRANG_THAI:
                raise LoiDP("Status '%s' không thuộc: %s" % (t["Status"], ", ".join(TRANG_THAI)))
            if t["Priority"] and t["Priority"] not in UU_TIEN:
                raise LoiDP("Priority phải thuộc: " + ", ".join(UU_TIEN))
            if t["Người phụ trách"].strip() and mem["nhan-su"] and chuan_ten(t["Người phụ trách"]) not in ns_ten():
                raise LoiDP("Người phụ trách '%s' không có ở Tab 03 — Agent không tự tạo nhân sự (thêm nhân sự bằng đề xuất riêng)." % t["Người phụ trách"])
            ids = {r["Task ID"] for r in rows}
            for d in tach_id(t["Dependency"]):
                if d not in ids:
                    raise LoiDP("Dependency '%s' của %s không tồn tại." % (d, key))
            if t["Activity ID"] and t["Activity ID"] not in {a["Activity ID"] for a in mem["ke-hoach"]}:
                raise LoiDP("Activity ID '%s' của %s chưa có ở Tab 01." % (t["Activity ID"], key))
    # vòng phụ thuộc sau khi áp toàn bộ
    deps, _ = do_thi(mem["task"])
    v = co_vong(deps)
    if v:
        raise LoiDP("Thay đổi tạo vòng phụ thuộc: " + " → ".join(v[0]))
    # ghi
    for tab in mem:
        ws.luu(tab, mem[tab])
    for key, truong, cu, moi in nhat_ky:
        ghi_lich_su(ws, today_s, key, truong, cu, moi, de_xuat["ly_do"], nguoi_duyet, de_xuat["id"], trich)
    lam_moi_nhan_su(ws)
    return nhat_ky, canh_bao


def kiem_tra_chuyen_trang_thai(cur, moi, fields, nguoi_duyet, mem, canh_bao, today_s):
    cu = cur["Status"]
    tid = cur["Task ID"]
    tm = {r["Task ID"]: r for r in mem["task"]}
    link = fields.get("Link tài liệu", cur["Link tài liệu"]).strip()
    if moi == TT_XONG:
        if cu != TT_CHO:
            raise LoiDP("%s: chỉ chuyển 'Hoàn thành' từ 'Chờ duyệt' (hiện '%s') — phải qua bước duyệt đầu ra." % (tid, cu))
        if not link:
            raise LoiDP("%s: chưa có Link tài liệu — không có đầu ra kiểm chứng thì không đánh dấu Hoàn thành." % tid)
        ng_duyet_task = fields.get("Người duyệt", cur["Người duyệt"]).strip()
        if not ng_duyet_task:
            raise LoiDP("%s: Task chưa có Người duyệt — đặt Người duyệt trước (qua đề xuất)." % tid)
        if chuan_ten(ng_duyet_task) != chuan_ten(nguoi_duyet):
            raise LoiDP("%s: người duyệt của Task là '%s', không phải '%s'. Hoàn thành chỉ do đúng Người duyệt xác nhận." % (tid, ng_duyet_task, nguoi_duyet))
        cho = [d for d in tach_id(cur["Dependency"]) if d in tm and tm[d]["Status"] != TT_XONG]
        if cho:
            raise LoiDP("%s: còn phụ thuộc chưa hoàn thành: %s." % (tid, ", ".join(cho)))
        cur["Xác nhận bởi"], cur["Ngày xác nhận"] = nguoi_duyet, today_s
    elif moi == TT_CHO:
        if not link:
            raise LoiDP("%s: gửi 'Chờ duyệt' cần Link tài liệu (đầu ra để người duyệt kiểm)." % tid)
        if cu not in (TT_DANG, TT_CHAN):
            raise LoiDP("%s: chỉ gửi duyệt từ 'Đang làm' (hiện '%s')." % (tid, cu))
    elif moi == TT_CHAN:
        ly = fields.get("Lý do bị chặn", cur["Lý do bị chặn"]).strip()
        if not ly:
            raise LoiDP("%s: chuyển 'Bị chặn' phải ghi 'Lý do bị chặn' (thiếu đầu vào/quyết định nào)." % tid)
    elif moi == TT_DANG:
        cho = [d for d in tach_id(cur["Dependency"]) if d in tm and tm[d]["Status"] not in (TT_XONG, TT_CHO)]
        if cho:
            canh_bao.append("%s: chuyển 'Đang làm' khi %s chưa có đầu ra." % (tid, ", ".join(cho)))
    if moi not in TRANG_THAI:
        raise LoiDP("Status '%s' không hợp lệ." % moi)


def cmd_duyet(ws, args, today):
    ws.can_ton_tai()
    if not args.nguoi_duyet.strip():
        raise LoiDP("Thiếu --nguoi-duyet.")
    if not (args.trich or "").strip():
        raise LoiDP("Thiếu --trich: dán nguyên văn câu người quản lý xác nhận trong hội thoại (Agent không tự duyệt).")
    ds = ws.de_xuat()
    out = []
    for pid in args.ids:
        d = next((x for x in ds if x["id"] == pid), None)
        if not d:
            raise LoiDP("Không có đề xuất %s." % pid)
        if d["trang_thai"] != "Chờ duyệt":
            raise LoiDP("%s đã ở trạng thái '%s'." % (pid, d["trang_thai"]))
        nk, cb = ap_dung_ops(ws, d, args.nguoi_duyet, args.trich, today)
        d.update({"trang_thai": "Đã duyệt", "duyet_boi": args.nguoi_duyet, "trich": args.trich, "duyet_luc": today.isoformat()})
        ws.json_luu("de-xuat.json", ds)
        out.append("Đã duyệt & áp dụng %s (%d thay đổi, ghi Lịch sử)." % (pid, len(nk)))
        out += ["  ! " + w for w in cb]
    return "\n".join(out)


def cmd_tu_choi(ws, args, today):
    ds = ws.de_xuat()
    d = next((x for x in ds if x["id"] == args.id), None)
    if not d:
        raise LoiDP("Không có đề xuất %s." % args.id)
    if d["trang_thai"] != "Chờ duyệt":
        raise LoiDP("%s đã ở trạng thái '%s'." % (args.id, d["trang_thai"]))
    d.update({"trang_thai": "Từ chối", "duyet_boi": args.nguoi_duyet, "ly_do_tu_choi": args.ly_do, "duyet_luc": today.isoformat()})
    ws.json_luu("de-xuat.json", ds)
    ghi_lich_su(ws, today.isoformat(), "(đề xuất " + args.id + ")", "Từ chối đề xuất", "Chờ duyệt", "Từ chối", args.ly_do or "", args.nguoi_duyet or "", args.id, args.trich or "")
    return "Đã từ chối %s (dữ liệu không đổi, đã ghi Lịch sử)." % args.id


def mo_ta_de_xuat(d):
    dong = ["**%s** [%s] — %s" % (d["id"], d["trang_thai"], d.get("ly_do", "")),
            "Nguồn: %s · Tạo: %s" % (d.get("nguon", ""), d.get("tao_luc", ""))]
    for op in d["ops"]:
        f = "; ".join("%s=%s" % (k, v) for k, v in op.get("fields", {}).items())
        dong.append("- %s %s %s: %s" % (op["op"].upper(), TABS[op["tab"]]["ten"], op["key"], f))
    if d.get("duyet_boi"):
        dong.append("Duyệt bởi: %s (%s) — trích: %s" % (d["duyet_boi"], d.get("duyet_luc", ""), d.get("trich", "")))
    return "\n".join(dong)


# ---- tạo đề xuất từ CLI
def cmd_de_xuat(ws, args, today):
    ws.can_ton_tai()
    if args.hanh == "ds":
        ds = ws.de_xuat()
        if args.trang_thai:
            ds = [d for d in ds if d["trang_thai"] == args.trang_thai]
        return bang_md(["ID", "Trạng thái", "Số thay đổi", "Lý do", "Ngày"], [[d["id"], d["trang_thai"], len(d["ops"]), d.get("ly_do", ""), d["tao_luc"]] for d in ds])
    if args.hanh == "xem":
        d = next((x for x in ws.de_xuat() if x["id"] == args.id), None)
        if not d:
            raise LoiDP("Không có đề xuất %s." % args.id)
        return mo_ta_de_xuat(d)
    if not args.ly_do:
        raise LoiDP("Thiếu --ly-do.")
    tab = TAB_ALIAS.get(args.tab)
    if not tab or not TABS[tab]["sua_duoc"]:
        raise LoiDP("--tab phải là ke-hoach | task | nhan-su")
    fields = chuan_hoa_truong(tab, parse_set(args.dat))
    ops = []
    if args.hanh == "them":
        if not args.key:
            raise LoiDP("Thiếu --key (ID mới).")
        ops.append({"op": "them", "tab": tab, "key": args.key, "fields": fields})
    elif args.hanh == "sua":
        if not args.key:
            raise LoiDP("Thiếu --key.")
        ops.append({"op": "sua", "tab": tab, "key": args.key, "fields": fields})
    pid = tao_de_xuat(ws, ops, args.ly_do, args.nguon or "người dùng yêu cầu", today)
    return "Đã tạo đề xuất %s (chưa áp dụng). Cần người quản lý duyệt: dp.py duyet %s --nguoi-duyet \"…\" --trich \"…\"" % (pid, pid)


def doc_csv_tab(path):
    with open(path, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def cmd_nhap_ke_hoach(ws, args, today):
    """Đưa một file CSV (Execution Plan hoặc Task List) vào ĐỀ XUẤT — chưa ghi vào tab."""
    ws.can_ton_tai()
    tab = TAB_ALIAS.get(args.tab)
    if tab not in ("ke-hoach", "task", "nhan-su"):
        raise LoiDP("--tab phải là ke-hoach | task | nhan-su")
    rows = doc_csv_tab(args.file)
    kcol = TABS[tab]["khoa"]
    cot = TABS[tab]["cot"]
    cu = {r[kcol] for r in ws.doc(tab)}
    ops = []
    for r in rows:
        k = (r.get(kcol) or "").strip()
        if not k:
            raise LoiDP("Dòng thiếu %s." % kcol)
        fields = chuan_hoa_truong(tab, {c: (r.get(c) or "") for c in cot if c != kcol and c in r})
        ops.append({"op": "sua" if k in cu else "them", "tab": tab, "key": k, "fields": fields})
    pid = tao_de_xuat(ws, ops, args.ly_do or "Nhập từ file %s" % os.path.basename(args.file), os.path.basename(args.file), today)
    return "Đã tạo đề xuất %s gồm %d dòng (%d thêm, %d sửa). Chưa áp dụng — chờ duyệt." % (
        pid, len(ops), sum(o["op"] == "them" for o in ops), sum(o["op"] == "sua" for o in ops))


# --------------------------------------------------------------------------------------
# Replanning (Module 06)
# --------------------------------------------------------------------------------------
def cmd_thay_doi(ws, args, today):
    ws.can_ton_tai()
    tm = ws.task_map()
    if args.hanh == "doi-han":
        if args.task not in tm:
            raise LoiDP("Không có Task %s." % args.task)
        moi = chuan_ngay(args.deadline_moi)
        t = tm[args.task]
        _, nguoc = do_thi(ws.tasks())
        ops = [{"op": "sua", "tab": "task", "key": args.task, "fields": {"Deadline": moi}}]
        old = ngay(t["Deadline"])
        sau = [x for x in phia_sau(args.task, nguoc) if tm[x]["Status"] not in DONE_LIKE]
        ket = ["Task %s: Deadline %s → %s." % (args.task, t["Deadline"] or "(chưa có)", moi)]
        anh = []
        for x in sau:
            tx = tm[x]
            dx = ngay(tx["Deadline"])
            direct = args.task in tach_id(tx["Dependency"])
            if direct and dx and dx < ngay(moi):
                anh.append((x, tx["Deadline"], "Deadline hiện tại sớm hơn ngày mới của %s — xung đột" % args.task))
            elif dx:
                anh.append((x, tx["Deadline"], "phụ thuộc gián tiếp — kiểm tra lại"))
            else:
                anh.append((x, "(chưa có)", "chưa có Deadline"))
        if args.keo_theo and old:
            delta = (ngay(moi) - old).days
            for x, dl, _ in anh:
                if dl != "(chưa có)":
                    nd = (ngay(dl) + dt.timedelta(days=delta)).isoformat()
                    ops.append({"op": "sua", "tab": "task", "key": x, "fields": {"Deadline": nd}})
            ket.append("Kèm đề xuất dời %d Task phía sau cùng %+d ngày (ĐỀ XUẤT — quản lý có thể từ chối/sửa)." % (len(ops) - 1, delta))
        pid = tao_de_xuat(ws, ops, args.ly_do, args.nguon or "replanning", today)
        out = ["## Phân tích thay đổi Deadline — " + args.task, *ket, "",
               bang_md(["Task bị ảnh hưởng", "Deadline hiện tại", "Ghi chú"], [[a, b, c] for a, b, c in anh]), "",
               "Đã tạo đề xuất **%s** (chưa áp dụng). Lưu ý: ngân sách/KPI nếu bị tác động phải do quản lý quyết định." % pid]
        return "\n".join(out)
    if args.hanh == "doi-nguoi":
        t = tm.get(args.task)
        if not t:
            raise LoiDP("Không có Task %s." % args.task)
        ns = {chuan_ten(r["Tên nhân sự"]): r for r in ws.doc("nhan-su")}
        if chuan_ten(args.nguoi) not in ns:
            raise LoiDP("'%s' không có ở Tab 03 — Agent không tự tạo nhân sự." % args.nguoi)
        lam_moi_nhan_su(ws)
        r = {chuan_ten(x["Tên nhân sự"]): x for x in ws.doc("nhan-su")}[chuan_ten(args.nguoi)]
        pid = tao_de_xuat(ws, [{"op": "sua", "tab": "task", "key": args.task, "fields": {"Người phụ trách": args.nguoi}}], args.ly_do, args.nguon or "replanning", today)
        return ("## Đổi người phụ trách %s: %s → %s\n- %s đang giữ %s Task mở, khối lượng khai báo: %s, trạng thái: %s.\nĐã tạo đề xuất **%s** (chưa áp dụng)."
                % (args.task, t["Người phụ trách"] or "(chưa có)", args.nguoi, r["Tên nhân sự"], r["Số Task đang phụ trách"], r["Khối lượng công việc"] or "chưa khai báo", r["Trạng thái làm việc"] or "—", pid))
    if args.hanh == "tam-dung":
        t = tm.get(args.task)
        if not t:
            raise LoiDP("Không có Task %s." % args.task)
        _, nguoc = do_thi(ws.tasks())
        sau = [x for x in phia_sau(args.task, nguoc) if tm[x]["Status"] not in DONE_LIKE]
        pid = tao_de_xuat(ws, [{"op": "sua", "tab": "task", "key": args.task, "fields": {"Status": TT_TAMDUNG}}], args.ly_do, args.nguon or "replanning", today)
        return "## Tạm dừng %s\nTask phía sau bị ảnh hưởng: %s\nĐã tạo đề xuất **%s** (chưa áp dụng)." % (args.task, ", ".join(sau) or "không có", pid)
    raise LoiDP("Hành động lạ.")


# --------------------------------------------------------------------------------------
# Nhận báo cáo từ 3 Agent chuyên môn (Tab 05 — chuẩn thống nhất)
# --------------------------------------------------------------------------------------
KHOA_NHAN = {"project_id": "Project ID", "campaign_id": "Campaign ID", "task_id": "Task ID",
             "ten_cong_viec": "Tên công việc", "dau_ra": "Đầu ra", "trang_thai": "Trạng thái",
             "deadline": "Deadline", "van_de": "Vấn đề cần xử lý", "link": "Link tài liệu",
             "chi_so": "Chỉ số", "gia_tri": "Giá trị", "muc_tieu": "Giá trị mục tiêu",
             "don_vi": "Đơn vị", "loai_du_lieu": "Loại dữ liệu", "ghi_chu": "Ghi chú"}
LOAI_BAO_CAO = ["Research Report", "Content Report", "Ads Report", "Marketing KPI", "Campaign Status", "Vấn đề và đề xuất"]


def nhan_bao_cao(ws, goi, today):
    """goi: {"nguon","loai","ky","items":[...]} → ghi Tab 05, tạo đề xuất cập nhật Task nếu trạng thái khác."""
    ws.can_ton_tai()
    nguon, loai, ky = goi.get("nguon", "").strip(), goi.get("loai", "").strip(), goi.get("ky", "").strip()
    if not nguon or not loai or not ky:
        raise LoiDP("Gói báo cáo cần 'nguon' (Agent nào), 'loai' (%s) và 'ky' (kỳ dữ liệu)." % " | ".join(LOAI_BAO_CAO))
    if loai not in LOAI_BAO_CAO:
        raise LoiDP("'loai' phải thuộc: " + " | ".join(LOAI_BAO_CAO))
    items = goi.get("items") or []
    if not items:
        raise LoiDP("Gói báo cáo không có 'items'.")
    rows = ws.doc("bao-cao")
    ha = {r["Ghi chú"] for r in rows if r["Ghi chú"].startswith("#")}
    tm = ws.task_map()
    moi, bo_qua, canh_bao, ops = 0, 0, [], []
    for it in items:
        row = {c: "" for c in TABS["bao-cao"]["cot"]}
        for k, v in it.items():
            if k not in KHOA_NHAN:
                raise LoiDP("Khoá lạ '%s' trong items. Hợp lệ: %s" % (k, ", ".join(KHOA_NHAN)))
            row[KHOA_NHAN[k]] = "" if v is None else str(v)
        if not (row["Tên công việc"] or row["Chỉ số"] or row["Vấn đề cần xử lý"]):
            raise LoiDP("Mỗi item cần ít nhất một trong: ten_cong_viec | chi_so | van_de.")
        if row["Chỉ số"] and not row["Giá trị"] and not row["Ghi chú"]:
            raise LoiDP("Chỉ số '%s' thiếu giá trị — Agent không tự tạo số liệu." % row["Chỉ số"])
        if row["Deadline"]:
            row["Deadline"] = chuan_ngay(row["Deadline"])
        if row["Trạng thái"] and row["Trạng thái"] not in TRANG_THAI:
            canh_bao.append("Trạng thái '%s' của item '%s' không thuộc 6 trạng thái chuẩn — giữ nguyên để người quản lý xem." % (row["Trạng thái"], row["Tên công việc"] or row["Chỉ số"]))
        if not row["Loại dữ liệu"]:
            row["Loại dữ liệu"] = "Chưa xác định"
            canh_bao.append("Item '%s' không ghi Loại dữ liệu (Thực tế/Mô phỏng/Giả định/Đề xuất) — đánh dấu 'Chưa xác định'." % (row["Tên công việc"] or row["Chỉ số"]))
        elif row["Loại dữ liệu"] not in LOAI_DL:
            raise LoiDP("loai_du_lieu phải thuộc: " + ", ".join(LOAI_DL))
        dau = hashlib.sha1(json.dumps([nguon, loai, ky, sorted(row.items())], ensure_ascii=False).encode()).hexdigest()[:10]
        if "#" + dau in ha:
            bo_qua += 1
            continue
        row["Ghi chú"] = ("#" + dau + " " + row["Ghi chú"]).strip()
        row.update({"Report ID": "BC-%04d" % (len(rows) + 1), "Ngày nhận": today.isoformat(), "Kỳ dữ liệu": ky, "Nguồn": nguon, "Loại báo cáo": loai})
        rows.append(row)
        ha.add("#" + dau)
        moi += 1
        tid = row["Task ID"]
        if tid:
            if tid not in tm:
                canh_bao.append("Task ID '%s' trong báo cáo không có ở Tab 02 — chưa liên kết được." % tid)
            elif row["Trạng thái"] in TRANG_THAI and row["Trạng thái"] != tm[tid]["Status"]:
                f = {"Status": row["Trạng thái"]}
                if row["Link tài liệu"]:
                    f["Link tài liệu"] = row["Link tài liệu"]
                if row["Trạng thái"] == TT_CHAN and row["Vấn đề cần xử lý"]:
                    f["Lý do bị chặn"] = row["Vấn đề cần xử lý"]
                ops.append({"op": "sua", "tab": "task", "key": tid, "fields": f})
    ws.luu("bao-cao", rows)
    pid = ""
    if ops:
        pid = tao_de_xuat(ws, ops, "Agent '%s' báo trạng thái khác Tab 02 (kỳ %s)" % (nguon, ky), "báo cáo " + loai, today)
    out = ["Đã nhận %d dòng vào Tab 05 (bỏ qua %d dòng trùng)." % (moi, bo_qua)]
    if pid:
        out.append("Trạng thái Task khác Tab 02 → đã tạo đề xuất %s (chưa áp dụng; chờ xác nhận)." % pid)
    out += ["  ! " + w for w in canh_bao]
    return "\n".join(out)


# --------------------------------------------------------------------------------------
# Báo cáo
# --------------------------------------------------------------------------------------
def thong_ke(ws, today):
    ts = ws.tasks()
    c = lambda s: sum(1 for t in ts if t["Status"] == s)
    return {"tong": len(ts), "xong": c(TT_XONG), "dang": c(TT_DANG), "cho": c(TT_CHO), "chan": c(TT_CHAN),
            "chua": c(TT_CHUA), "tam": c(TT_TAMDUNG), "qua_han": sum(1 for t in ts if qua_han(t, today))}


def nhan_loai_du_lieu(ws):
    c = defaultdict(int)
    for t in ws.tasks():
        c[t["Loại dữ liệu"] or "Chưa xác định"] += 1
    return dict(c)


def khoi_van_hanh(ws, today):
    s = thong_ke(ws, today)
    ts = ws.tasks()
    pct = "%d%%" % round(100 * s["xong"] / s["tong"]) if s["tong"] else "—"
    out = ["### Tổng quan Task (Nguồn: Tab 02, tính đến %s)" % today.isoformat(),
           bang_md(["Tổng", "Hoàn thành", "Đang làm", "Chờ duyệt", "Bị chặn", "Quá hạn", "Chưa làm", "Tạm dừng", "Tỷ lệ hoàn thành*"],
                   [[s["tong"], s["xong"], s["dang"], s["cho"], s["chan"], s["qua_han"], s["chua"], s["tam"], pct]]),
           "_*Tỷ lệ hoàn thành = số Task 'Hoàn thành' (đã có Link đầu ra và được Người duyệt xác nhận) / tổng Task. 'Chờ duyệt' chưa tính là hoàn thành._",
           "_Loại dữ liệu trong Tab 02: " + ", ".join("%s: %d" % kv for kv in nhan_loai_du_lieu(ws).items()) + "_", ""]
    out += ["### Tiến độ theo nhóm / nhân sự", in_tien_do([r for r in tinh_tien_do(ws, today) if r["Nhóm chỉ số"] in ("Nhóm công việc", "Nhân sự")]), ""]
    lam_moi_nhan_su(ws)
    ns = ws.doc("nhan-su")
    out += ["### Khối lượng & nguồn lực (Nguồn: Tab 03)",
            bang_md(["Nhân sự", "Vai trò", "Khối lượng khai báo", "Task mở", "Trạng thái"],
                    [[r["Tên nhân sự"], r["Vai trò"], r["Khối lượng công việc"] or "chưa khai báo", r["Số Task đang phụ trách"], r["Trạng thái làm việc"] or "—"] for r in ns]), ""]
    ch = [t for t in ts if t["Status"] == TT_CHO]
    out += ["### Công việc chờ duyệt", bang_md(["Task ID", "Tên", "Người duyệt", "Link đầu ra"],
            [[t["Task ID"], t["Task Name"], t["Người duyệt"] or "(chưa có)", t["Link tài liệu"] or "(chưa có)"] for t in ch]), ""]
    f = kiem_tra(ws, today)
    out += ["### Vấn đề cần xử lý (Nguồn: kiểm tra dữ liệu + điều phối)", in_kiem_tra([x for x in f if x[0] in ("LỖI", "THIẾU", "CẢNH BÁO")]), ""]
    nghen = phan_tich_nghen(ws, today)
    out += ["### Điểm nghẽn & ảnh hưởng",
            bang_md(["Task ID", "Trạng thái", "Vấn đề", "Task phía sau", "Việc tiếp theo", "Người cần xác nhận"],
                    [[r["id"], r["status"], r["van_de"], r["so_sau"], r["tiep"], r["xac_nhan"]] for r in nghen])]
    return "\n".join(out)


def khoi_marketing(ws, today):
    rows = ws.doc("bao-cao")
    if not rows:
        return "### Kết quả Marketing\n_Chưa nhận báo cáo nào từ Agent Research/Content/Ads (Tab 05 trống). Agent Điều phối không tự tạo số liệu; chạy `nhan-bao-cao` khi có dữ liệu._"
    out = ["### Kết quả Marketing tổng hợp (Nguồn: Tab 05 — dữ liệu do các Agent chuyên môn gửi; Điều phối không phân tích lại)", ""]
    nhom = OrderedDict()
    for r in rows:
        nhom.setdefault((r["Nguồn"], r["Loại báo cáo"]), []).append(r)
    for (ng, loai), rs in nhom.items():
        out.append("#### %s — %s" % (ng, loai))
        tt = [r for r in rs if r["Tên công việc"] or r["Vấn đề cần xử lý"]]
        ch = [r for r in rs if r["Chỉ số"]]
        if tt:
            out.append(bang_md(["Kỳ", "Task ID", "Công việc", "Đầu ra", "Trạng thái", "Deadline", "Vấn đề", "Link", "Loại dữ liệu"],
                               [[r["Kỳ dữ liệu"], r["Task ID"] or "—", r["Tên công việc"], r["Đầu ra"] or "—", r["Trạng thái"] or "—", r["Deadline"] or "—",
                                 r["Vấn đề cần xử lý"] or "—", r["Link tài liệu"] or "—", r["Loại dữ liệu"]] for r in tt]))
        if ch:
            out.append(bang_md(["Kỳ", "Chỉ số", "Thực tế/Giá trị", "Mục tiêu", "Đơn vị", "Loại dữ liệu"],
                               [[r["Kỳ dữ liệu"], r["Chỉ số"], r["Giá trị"] or "—", r["Giá trị mục tiêu"] or "—", r["Đơn vị"] or "—", r["Loại dữ liệu"]] for r in ch]))
        out.append("")
    out.append("_Không cộng gộp số liệu khác kỳ, khác đơn vị, khác nguồn hoặc khác loại dữ liệu. Chỉ số 'Mô phỏng/Giả định' không được trình như kết quả thật._")
    return "\n".join(out)


def khoi_kpi(ws, today):
    return "### KPI: kế hoạch – thực tế – chênh lệch (Nguồn: Tab 05, do Agent chuyên môn gửi)\n" + in_kpi(ws)


def khoi_ke_hoach_thuc_te(ws, today):
    kh, ts = ws.doc("ke-hoach"), ws.tasks()
    if not kh:
        return ""
    rows = []
    for a in kh:
        con = [t for t in ts if t["Activity ID"] == a["Activity ID"]]
        x = sum(1 for t in con if t["Status"] == TT_XONG)
        rows.append([a["Activity ID"], a["Hoạt động"], a["Nhóm phụ trách"], a["Thời hạn"] or "chưa có", len(con), x,
                     ("%d%%" % round(100 * x / len(con))) if con else "—"])
    return "\n".join(["### Kế hoạch và thực tế theo hoạt động (Nguồn: Tab 01 + Tab 02)",
                      bang_md(["Hoạt động", "Tên", "Nhóm", "Thời hạn", "Task", "Hoàn thành", "Mức hoàn thành"], rows)])


def khoi_quyet_dinh(ws, today):
    nghen = phan_tich_nghen(ws, today)
    pend = [d for d in ws.de_xuat() if d["trang_thai"] == "Chờ duyệt"]
    out = ["### Quyết định cần quản lý đưa ra"]
    n = 0
    for d in pend:
        n += 1
        out.append("%d. Duyệt đề xuất %s — %s" % (n, d["id"], d.get("ly_do", "")))
    for r in nghen:
        if not r["dau_nguon"] and r["status"] != TT_CHO:
            continue
        n += 1
        out.append("%d. %s (%s): %s — người xác nhận: %s" % (n, r["id"], r["status"], r["tiep"], r["xac_nhan"]))
    if n == 0:
        out.append("_Không có quyết định đang chờ._")
    return "\n".join(out)


def ten_file_bao_cao(loai, today):
    """Quy ước tên file Buổi 6: 'Báo cáo <loại> – <kỳ>' (kỳ: DD.MM.YYYY, báo cáo tháng: MM.YYYY)."""
    ten = {"ngay": "ngày", "tuan": "tuần", "thang": "tháng", "van-hanh": "vận hành", "marketing": "Marketing"}[loai]
    ky = today.strftime("%m.%Y") if loai == "thang" else today.strftime("%d.%m.%Y")
    return "Báo cáo %s – %s.md" % (ten, ky)


def bao_cao(ws, loai, today):
    ws.can_ton_tai()
    hs = ws.ho_so()
    du_an = hs.get("ten_du_an", {}).get("gia_tri", "") or "(chưa đặt tên dự án)"
    dau = "# Báo cáo %s — %s\n_Ngày lập: %s · Dữ liệu từ workspace; nhãn Loại dữ liệu trong từng bảng._\n" % (
        {"ngay": "ngày", "tuan": "tuần", "thang": "tháng", "van-hanh": "vận hành", "marketing": "Marketing tổng hợp"}[loai], du_an, today.isoformat())
    if loai == "van-hanh":
        return "\n".join([dau, khoi_van_hanh(ws, today)])
    if loai == "marketing":
        return "\n".join([dau, khoi_ke_hoach_thuc_te(ws, today), "", khoi_kpi(ws, today), "", khoi_marketing(ws, today), "", khoi_quyet_dinh(ws, today)])
    ts = ws.tasks()
    r, nguoc = phan_loai_han(ws, today, 3 if loai == "ngay" else 7)
    if loai == "ngay":
        viec = [t for t in ts if t["Status"] in (TT_DANG, TT_CHUA) and (not t["Start Date"] or ngay(t["Start Date"]) <= today)
                and all(ws.task_map()[d]["Status"] in (TT_XONG, TT_CHO) for d in tach_id(t["Dependency"]) if d in ws.task_map())]
        out = [dau, "## 1. Việc cần làm hôm nay (đã đến ngày bắt đầu, không còn chờ việc trước)",
               bang_md(["Task ID", "Tên", "Người", "Deadline", "Status"], [[t["Task ID"], t["Task Name"], t["Người phụ trách"] or "—", t["Deadline"] or "—", t["Status"]] for t in viec]), "",
               "## 2. Việc sắp đến hạn (≤3 ngày) và quá hạn",
               bang_md(["Task ID", "Tên", "Người", "Deadline", "Ghi chú"],
                       [[t["Task ID"], t["Task Name"], t["Người phụ trách"] or "—", t["Deadline"], "quá hạn %d ngày" % n] for t, n in r["qua_han"]] +
                       [[t["Task ID"], t["Task Name"], t["Người phụ trách"] or "—", t["Deadline"], "còn %d ngày" % n] for t, n in r["sap_han"]]), "",
               "## 3. Việc bị chặn",
               bang_md(["Task ID", "Tên", "Lý do đã ghi", "Task phía sau"], [[t["Task ID"], t["Task Name"], t["Lý do bị chặn"] or "(chưa ghi)", len(phia_sau(t["Task ID"], nguoc))] for t in r["bi_chan"]]), "",
               "## 4. Việc cần người quản lý duyệt",
               bang_md(["Task ID", "Tên", "Người duyệt", "Link đầu ra"], [[t["Task ID"], t["Task Name"], t["Người duyệt"] or "(chưa có)", t["Link tài liệu"] or "(chưa có)"] for t in r["cho_duyet"]]) + "\n" +
               "\n".join("- Đề xuất %s chờ duyệt: %s" % (d["id"], d.get("ly_do", "")) for d in ws.de_xuat() if d["trang_thai"] == "Chờ duyệt")]
        return "\n".join(out)
    if loai == "tuan":
        nghen = phan_tich_nghen(ws, today)
        ut = [r_ for r_ in nghen][:5]
        out = [dau, "## 1. Tiến độ kế hoạch", khoi_ke_hoach_thuc_te(ws, today), "",
               "## 2. Task theo nhân sự và vấn đề phát sinh", khoi_van_hanh(ws, today), "",
               "## 3. Kết quả Content/Ads nhận từ Agent chuyên môn", khoi_kpi(ws, today), "", khoi_marketing(ws, today), "",
               "## 4. Việc ưu tiên tuần tiếp theo (đề xuất — cần quản lý duyệt)",
               "\n".join("%d. %s — %s (%s)" % (i, x["id"], x["tiep"], x["ten"]) for i, x in enumerate(ut, 1)) or "_Chưa có._", "",
               "## 5. Quyết định cần quản lý", khoi_quyet_dinh(ws, today)]
        return "\n".join(out)
    # tháng
    ls = ws.doc("lich-su")
    chan_lai = defaultdict(int)
    for l in ls:
        if l["Trường"] == "Status" and l["Giá trị mới"] == TT_CHAN:
            chan_lai[l["Task ID"]] += 1
    lap = [(k, v) for k, v in chan_lai.items() if v >= 2]
    doi_han = defaultdict(int)
    for l in ls:
        if l["Trường"] == "Deadline" and l["Giá trị cũ"]:
            doi_han[l["Task ID"]] += 1
    lap2 = [(k, v) for k, v in doi_han.items() if v >= 2]
    lam_moi_nhan_su(ws)
    out = [dau, "## 1. Mức độ hoàn thành kế hoạch", khoi_ke_hoach_thuc_te(ws, today), "",
           "## 2. Kết quả Marketing", khoi_kpi(ws, today), "", khoi_marketing(ws, today), "",
           "## 3. Nguồn lực sử dụng (Tab 03)",
           bang_md(["Nhân sự", "Vai trò", "Task mở", "Khối lượng khai báo"], [[r["Tên nhân sự"], r["Vai trò"], r["Số Task đang phụ trách"], r["Khối lượng công việc"] or "chưa khai báo"] for r in ws.doc("nhan-su")]), "",
           "## 4. Vấn đề lặp lại (Nguồn: Tab 06)",
           ("- Bị chặn từ 2 lần trở lên: " + ", ".join("%s (%d lần)" % kv for kv in lap)) if lap else "- Chưa có Task bị chặn lặp lại trong lịch sử.",
           ("- Dời Deadline từ 2 lần trở lên: " + ", ".join("%s (%d lần)" % kv for kv in lap2)) if lap2 else "- Chưa có Task bị dời Deadline lặp lại.", "",
           "## 5. Đề xuất điều chỉnh (đề xuất — cần quản lý duyệt)", in_dieu_phoi(ws, today).split("\n", 3)[-1], "",
           "## 6. Quyết định cần quản lý", khoi_quyet_dinh(ws, today)]
    return "\n".join(out)


# --------------------------------------------------------------------------------------
# KPI Kế hoạch – Thực tế – Chênh lệch (khớp bảng KPI tổng hợp của Buổi 6)
# --------------------------------------------------------------------------------------
def so(v):
    """Chuyển chuỗi số kiểu VN/EN → float; không chắc chắn thì None (không đoán)."""
    v = re.sub(r"[\s đ₫%]|VNĐ|vnd|VND", "", (v or ""), flags=re.I)
    if not v:
        return None
    if re.fullmatch(r"-?\d{1,3}(\.\d{3})+", v):
        v = v.replace(".", "")
    elif re.fullmatch(r"-?\d{1,3}(,\d{3})+", v):
        v = v.replace(",", "")
    elif re.fullmatch(r"-?\d+,\d+", v):
        v = v.replace(",", ".")
    try:
        return float(v)
    except ValueError:
        return None


def dep_so(x):
    return ("%d" % x) if abs(x - round(x)) < 1e-9 else ("%.2f" % x)


def bang_kpi(ws):
    """list dict: Chỉ số, Kế hoạch, Thực tế, Chênh lệch, % so với KH, Nguồn, Kỳ đo, Đơn vị, Loại dữ liệu."""
    rows = [r for r in ws.doc("bao-cao") if r["Chỉ số"]]
    nhom = OrderedDict()
    for r in rows:
        nhom.setdefault((r["Chỉ số"], r["Đơn vị"], r["Kỳ dữ liệu"]), []).append(r)
    out = []
    for (cs, dv, ky), rs in nhom.items():
        mt = list(OrderedDict.fromkeys(r["Giá trị mục tiêu"] for r in rs if r["Giá trị mục tiêu"]))
        thuc = [r for r in rs if r["Giá trị"]]
        if not thuc:
            out.append({"Chỉ số": cs, "Kế hoạch": mt[0] if len(mt) == 1 else "", "Thực tế": "chưa có", "Chênh lệch": "chưa tính",
                        "% so với KH": "", "Nguồn": ", ".join(sorted({r["Nguồn"] for r in rs})), "Kỳ đo": ky, "Đơn vị": dv,
                        "Loại dữ liệu": ", ".join(sorted({r["Loại dữ liệu"] for r in rs}))})
            continue
        for a in thuc:
            kh = a["Giá trị mục tiêu"] or (mt[0] if len(mt) == 1 else "")
            chenh, pct = "chưa tính", ""
            if not kh:
                chenh = "chưa tính (chưa có kế hoạch)" if not mt else "chưa tính (có nhiều mục tiêu khác nhau)"
            else:
                x, y = so(a["Giá trị"]), so(kh)
                if x is None or y is None:
                    chenh = "chưa tính (không phải số)"
                else:
                    chenh = ("%+g" % (x - y)) if abs((x - y) - round(x - y)) < 1e-9 else "%+.2f" % (x - y)
                    pct = ("%+.0f%%" % (100 * (x - y) / y)) if y else ""
            out.append({"Chỉ số": cs, "Kế hoạch": kh or "chưa có", "Thực tế": a["Giá trị"], "Chênh lệch": chenh, "% so với KH": pct,
                        "Nguồn": a["Nguồn"], "Kỳ đo": ky, "Đơn vị": dv, "Loại dữ liệu": a["Loại dữ liệu"]})
    return out


def in_kpi(ws):
    k = bang_kpi(ws)
    if not k:
        return "_Chưa có chỉ số KPI nào trong Tab 05 (Agent chuyên môn chưa gửi). Không tự tạo số._"
    cols = ["Chỉ số", "Kế hoạch", "Thực tế", "Chênh lệch", "% so với KH", "Đơn vị", "Nguồn", "Kỳ đo", "Loại dữ liệu"]
    return bang_md(cols, [[r[c] for c in cols] for r in k]) + \
        "\n_Chênh lệch chỉ tính khi có cả kế hoạch và thực tế là số, cùng chỉ số, đơn vị, kỳ đo; không cộng gộp giữa các nguồn._"


# --------------------------------------------------------------------------------------
# Xuất dữ liệu cho Dashboard (Buổi 6) — bảng phẳng, chỉ đọc
# --------------------------------------------------------------------------------------
def viet_csv(path, cot, rows):
    with open(path, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cot, lineterminator="\n")
        w.writeheader()
        for r in rows:
            w.writerow({c: r.get(c, "") for c in cot})


def xuat_dashboard(ws, today, thu_muc=None):
    out = thu_muc or ws.p("dashboard-data")
    os.makedirs(out, exist_ok=True)
    ts = ws.tasks()
    tm = {t["Task ID"]: t for t in ts}
    _, nguoc = do_thi(ts)
    cv = []
    for t in ts:
        r = dict(t)
        d = ngay(t["Deadline"])
        r["Quá hạn"] = "Có" if qua_han(t, today) else "Không"
        r["Số ngày trễ"] = str((today - d).days) if qua_han(t, today) else ""
        r["Task phía sau chưa xong"] = str(len([x for x in phia_sau(t["Task ID"], nguoc) if tm[x]["Status"] not in DONE_LIKE]))
        r["Tính đến ngày"] = today.isoformat()
        cv.append(r)
    cot_cv = TABS["task"]["cot"] + ["Quá hạn", "Số ngày trễ", "Task phía sau chưa xong", "Tính đến ngày"]
    viet_csv(os.path.join(out, "cong-viec.csv"), cot_cv, cv)
    td = tinh_tien_do(ws, today)
    viet_csv(os.path.join(out, "tien-do.csv"), TABS["tien-do"]["cot"], td)
    ng = phan_tich_nghen(ws, today)
    viet_csv(os.path.join(out, "diem-nghen.csv"),
             ["Task ID", "Trạng thái", "Vấn đề", "Task phía sau", "Số Task phía sau", "Deadline sớm nhất phía sau", "Việc tiếp theo", "Người cần xác nhận", "Đầu nguồn"],
             [{"Task ID": r["id"], "Trạng thái": r["status"], "Vấn đề": r["van_de"], "Task phía sau": ", ".join(r["sau"]), "Số Task phía sau": r["so_sau"],
               "Deadline sớm nhất phía sau": r["han_som_nhat"], "Việc tiếp theo": r["tiep"], "Người cần xác nhận": r["xac_nhan"], "Đầu nguồn": "Có" if r["dau_nguon"] else "Không"} for r in ng])
    kt = kiem_tra(ws, today)
    viet_csv(os.path.join(out, "kiem-tra-du-lieu.csv"), ["Mức", "Mã", "Đối tượng", "Mô tả"],
             [dict(zip(["Mức", "Mã", "Đối tượng", "Mô tả"], x)) for x in kt])
    viet_csv(os.path.join(out, "ke-hoach.csv"), TABS["ke-hoach"]["cot"], ws.doc("ke-hoach"))
    viet_csv(os.path.join(out, "bao-cao-agent.csv"), TABS["bao-cao"]["cot"], ws.doc("bao-cao"))
    kp = bang_kpi(ws)
    cot_kpi = ["Chỉ số", "Kế hoạch", "Thực tế", "Chênh lệch", "% so với KH", "Đơn vị", "Nguồn", "Kỳ đo", "Loại dữ liệu"]
    viet_csv(os.path.join(out, "kpi.csv"), cot_kpi, kp)
    nguon = []
    for ten, rows in (("cong-viec.csv", cv), ("tien-do.csv", td), ("diem-nghen.csv", ng), ("kiem-tra-du-lieu.csv", kt),
                      ("ke-hoach.csv", ws.doc("ke-hoach")), ("bao-cao-agent.csv", ws.doc("bao-cao")), ("kpi.csv", kp)):
        nguon.append({"Bảng": ten, "Số dòng": len(rows), "Tính đến ngày": today.isoformat(),
                      "Ghi chú": "NGUỒN TRỐNG — Dashboard phải hiện 'chưa có dữ liệu', không hiện số 0" if not rows else ""})
    viet_csv(os.path.join(out, "nguon-va-ky.csv"), ["Bảng", "Số dòng", "Tính đến ngày", "Ghi chú"], nguon)
    return out, nguon


# --------------------------------------------------------------------------------------
# Cải tiến (Buổi 6): quyết định cải tiến đã duyệt → Task + Task đánh giá lại KPI
# --------------------------------------------------------------------------------------
def cmd_cai_tien(ws, args, today):
    ws.can_ton_tai()
    thieu = [n for n, v in (("--ma", args.ma), ("--van-de", args.van_de), ("--bang-chung", args.bang_chung),
                            ("--hanh-dong", args.hanh_dong), ("--kpi-kiem-tra", args.kpi_kiem_tra),
                            ("--nguoi-duyet-qd", args.nguoi_duyet_qd), ("--trich-qd", args.trich_qd),
                            ("--task-id", args.task_id)) if not (v or "").strip()]
    if thieu:
        raise LoiDP("Thiếu: %s. Quyết định cải tiến phải có vấn đề, bằng chứng, hành động, KPI kiểm tra, người duyệt và câu duyệt nguyên văn." % ", ".join(thieu))
    if not (args.ngay_danh_gia_lai or "").strip():
        raise LoiDP("Thiếu --ngay-danh-gia-lai: ngày đánh giá lại do người quản lý/lịch chiến dịch cung cấp; Agent không tự đặt.")
    dg = chuan_ngay(args.ngay_danh_gia_lai)
    if any(t["Mã quyết định"] == args.ma for t in ws.tasks()):
        raise LoiDP("Mã quyết định %s đã có Task — không tạo trùng." % args.ma)
    hs = ws.ho_so()
    proj = args.project_id or hs.get("project_id", {}).get("gia_tri", "")
    if not proj:
        raise LoiDP("Thiếu --project-id (hoặc đặt project_id trong hồ sơ).")
    mo_ta = ("Vấn đề: %s. Bằng chứng: %s. Giả thuyết (chưa kiểm chứng): %s. Quyết định duyệt bởi %s — \"%s\"."
             % (args.van_de, args.bang_chung, args.gia_thuyet or "không ghi", args.nguoi_duyet_qd, args.trich_qd))
    chung = {"Project ID": proj, "Campaign ID": args.campaign_id or "", "Activity ID": args.activity_id or "",
             "Nhóm công việc": args.nhom or "Cải tiến", "Người phụ trách": args.nguoi_phu_trach or "",
             "Người duyệt": args.nguoi_duyet_qd, "Priority": args.priority or "", "Mã quyết định": args.ma,
             "Ngày đánh giá lại": dg, "Loại dữ liệu": "Quyết định đã duyệt"}
    t1 = dict(chung, **{"Task Name": args.ten_task or args.hanh_dong[:90], "Mô tả": mo_ta, "Deadline": chuan_ngay(args.deadline) if args.deadline else "",
                        "Đầu vào": "Bằng chứng: " + args.bang_chung,
                        "Output": "Hành động cải tiến đã thực hiện, có link bằng chứng",
                        "Completion Criteria": "Hành động hoàn tất, có link bằng chứng; KPI kiểm tra lại: %s" % args.kpi_kiem_tra})
    t2 = dict(chung, **{"Task Name": "Đánh giá lại KPI: " + args.kpi_kiem_tra[:70], "Mô tả": "Đánh giá lại sau cải tiến %s (%s)." % (args.ma, args.hanh_dong),
                        "Deadline": dg, "Dependency": args.task_id, "Đầu vào": "Số liệu kỳ sau cải tiến, ghi rõ nguồn và kỳ",
                        "Output": "Kết quả kiểm tra KPI ghi vào Nhật ký quyết định",
                        "Completion Criteria": "Có số liệu kỳ sau (ghi nguồn, kỳ), so với KPI '%s'; kết luận Giữ/Sửa/Mở rộng/Dừng được người duyệt xác nhận" % args.kpi_kiem_tra})
    ops = [{"op": "them", "tab": "task", "key": args.task_id, "fields": chuan_hoa_truong("task", t1)},
           {"op": "them", "tab": "task", "key": args.task_id + "-DG", "fields": chuan_hoa_truong("task", t2)}]
    pid = tao_de_xuat(ws, ops, "Cải tiến %s: %s" % (args.ma, args.van_de), "Quyết định cải tiến (Buổi 6)", today)
    return "\n".join([
        "Đã tạo đề xuất **%s** gồm 2 Task (chưa áp dụng): %s (hành động) và %s-DG (đánh giá lại KPI ngày %s, phụ thuộc %s)." % (pid, args.task_id, args.task_id, dg, args.task_id),
        "", "Dòng để ghi vào tab \"07. Nhật ký quyết định\" của file \"Dữ liệu & Dashboard Marketing\" (Agent không tự ghi sang file khác):",
        bang_md(["Ngày", "Vấn đề", "Dữ liệu căn cứ", "Quyết định", "Người duyệt", "Kết quả kiểm tra"],
                [[today.isoformat(), args.van_de, args.bang_chung, args.hanh_dong, args.nguoi_duyet_qd, "Chưa kiểm tra — đánh giá lại %s (Task %s-DG)" % (dg, args.task_id)]])])


# --------------------------------------------------------------------------------------
# Google Sheets (qua connector Google Sheets của Claude: xuất giá trị / nhập giá trị)
# --------------------------------------------------------------------------------------
def ten_sheet(ws, tab):
    """Tên tab trên Google Sheets: mặc định theo TABS; ho-so.json có thể đặt 'ten_tab_sheets' để khớp file có sẵn (vd '13b. Task')."""
    tuy = ws.ho_so().get("ten_tab_sheets") if hasattr(ws, "ho_so") else None
    if isinstance(tuy, dict) and tuy.get(tab):
        return str(tuy[tab])
    return TABS[tab]["ten"]


def sheet_xuat(ws, today, tabs=None):
    tien = tinh_tien_do(ws, today)
    lam_moi_nhan_su(ws)
    ws.luu("tien-do", tien)
    out = []
    for tab in (tabs or list(TABS)):
        info = TABS[tab]
        rows = ws.doc(tab)
        values = [info["cot"]] + [[r.get(c, "") for c in info["cot"]] for r in rows]
        ten = ten_sheet(ws, tab)
        payload = {"tab": ten, "range": "'%s'!A1" % ten, "values": values}
        path = ws.p("sheets-out", tab + ".json")
        ghi_atomic(path, json.dumps(payload, ensure_ascii=False, indent=1))
        out.append((tab, ten, len(rows), path))
    return out


def doc_values(path):
    with open(path, encoding="utf-8") as f:
        d = json.load(f)
    if isinstance(d, dict):
        if "values" in d:
            d = d["values"]
        elif "valueRanges" in d and d["valueRanges"]:
            d = d["valueRanges"][0].get("values", [])
        else:
            raise LoiDP("File JSON không có khoá 'values' (xuất từ get_values của connector Google Sheets).")
    if not isinstance(d, list) or not d:
        raise LoiDP("Không có dữ liệu trong file.")
    return d


def sheet_nhap(ws, tab, path, today):
    """So sánh giá trị từ Sheets với bản local → tạo ĐỀ XUẤT (không ghi thẳng, không xoá)."""
    tab = TAB_ALIAS.get(tab)
    if tab not in ("ke-hoach", "task", "nhan-su"):
        raise LoiDP("Chỉ nhập tab 01/02/03. Tab 04 là bảng suy ra; Tab 05 nhận qua nhan-bao-cao; Tab 06 chỉ Agent ghi.")
    vals = doc_values(path)
    info = TABS[tab]
    kcol = info["khoa"]
    hi = next((i for i, r in enumerate(vals) if kcol in [str(c).strip() for c in r]), None)
    if hi is None:
        raise LoiDP("Không tìm thấy hàng tiêu đề chứa cột '%s'." % kcol)
    head = [str(c).strip() for c in vals[hi]]
    lo_cot = [c for c in head if c and c not in info["cot"]]
    cur = {r[kcol]: r for r in ws.doc(tab)}
    bo = COT_TU_TINH.get(tab, set())
    ops, thieu, khoi_dong = [], [], set()
    for r in vals[hi + 1:]:
        cells = {head[i]: (str(r[i]).strip() if i < len(r) else "") for i in range(len(head)) if head[i] in info["cot"]}
        k = cells.get(kcol, "")
        if not k:
            continue
        khoi_dong.add(k)
        f = {}
        for c, v in cells.items():
            if c == kcol or c in bo:
                continue
            if c in ("Start Date", "Deadline", "Thời hạn", "Ngày đánh giá lại") and v:
                v = chuan_ngay(v)
            if k not in cur or cur[k].get(c, "") != v:
                f[c] = v
        if k not in cur:
            ops.append({"op": "them", "tab": tab, "key": k, "fields": {c: v for c, v in f.items() if v != ""}})
        elif f:
            ops.append({"op": "sua", "tab": tab, "key": k, "fields": f})
    thieu = [k for k in cur if k not in khoi_dong]
    msg = []
    if lo_cot:
        msg.append("Bỏ qua cột lạ: " + ", ".join(lo_cot))
    if thieu:
        msg.append("Có trên máy nhưng không thấy trên Sheets (KHÔNG xoá): " + ", ".join(thieu))
    if not ops:
        return "\n".join(["Không có khác biệt giữa Sheets và bản local (tab %s)." % ten_sheet(ws, tab)] + msg)
    pid = tao_de_xuat(ws, ops, "Đồng bộ từ Google Sheets — tab %s" % ten_sheet(ws, tab), "Google Sheets", today)
    return "\n".join(["Phát hiện %d dòng khác biệt (%d thêm, %d sửa) → đề xuất %s (chưa áp dụng; Hoàn thành/đổi người/đổi hạn vẫn phải qua duyệt)." % (
        len(ops), sum(o["op"] == "them" for o in ops), sum(o["op"] == "sua" for o in ops), pid)] + msg)


# --------------------------------------------------------------------------------------
# status (khôi phục ngữ cảnh đầu phiên)
# --------------------------------------------------------------------------------------
def tom_tat_trang_thai(ws, today):
    ws.can_ton_tai()
    hs = ws.ho_so()
    s = thong_ke(ws, today)
    ds = [d for d in ws.de_xuat() if d["trang_thai"] == "Chờ duyệt"]
    tt = ws.json_doc("trang-thai.json", {"phien": []})
    out = ["# Trạng thái workspace — %s" % ws.root,
           "Dự án: %s" % (hs.get("ten_du_an", {}).get("gia_tri") or "(chưa đặt)"),
           "Task: %d (xong %d · đang %d · chờ duyệt %d · chặn %d · quá hạn %d · chưa làm %d · tạm dừng %d)" % (
               s["tong"], s["xong"], s["dang"], s["cho"], s["chan"], s["qua_han"], s["chua"], s["tam"]),
           "Hoạt động: %d · Nhân sự: %d · Báo cáo Agent: %d · Dòng lịch sử: %d" % (len(ws.doc("ke-hoach")), len(ws.doc("nhan-su")), len(ws.doc("bao-cao")), len(ws.doc("lich-su"))),
           "Đề xuất chờ duyệt: %d%s" % (len(ds), (" (" + ", ".join(d["id"] for d in ds) + ")") if ds else ""), "",
           "Đầu vào:"]
    for ten, co in dau_vao(ws):
        out.append("  [%s] %s" % ("x" if co else " ", ten))
    ph = tt.get("phien", [])[-3:]
    if ph:
        out += ["", "Ghi chú phiên gần nhất:"] + ["  - %s: %s" % (p["ngay"], p["ghi_chu"]) for p in ph]
    return "\n".join(out)


# --------------------------------------------------------------------------------------
# CLI
# --------------------------------------------------------------------------------------
# --------------------------------------------------------------------------------------
# Giao việc cho Agent chuyên môn (Research / Content / Ads / Design / Video)
# Agent Điều phối CHỈ soạn phiếu giao việc; không tự chạy lệnh của Agent khác.
# --------------------------------------------------------------------------------------

def doc_agent_map(ws):
    for path in (ws.p("agent-map.json"), os.path.join(PLUGIN_ROOT, "templates", "agent-map.json")):
        if os.path.isfile(path):
            with open(path, encoding="utf-8") as f:
                return json.load(f)["agents"]
    raise LoiDP("Không tìm thấy agent-map.json.")


def goi_y_agent(am, t):
    """Trả danh sách ứng viên (điểm, agent, mục lệnh) cho một Task, theo từ khoá không dấu."""
    van = " " + re.sub(r"[^a-z0-9]+", " ", bo_dau(" ".join([t.get("Task Name", ""), t.get("Nhóm công việc", ""), t.get("Mô tả", "")]).lower())) + " "
    kq = []
    for ak, a in am.items():
        diem_nhom = sum(1 for k in a.get("nhom", []) if (" %s " % k) in van)
        for m in a["lenh"]:
            d_lenh = sum(2 for k in m["tu_khoa"] if (" %s " % k) in van)
            if d_lenh:
                kq.append((d_lenh + diem_nhom, ak, m))
    kq.sort(key=lambda x: -x[0])
    return kq


def cmd_giao_agent(ws, args, today):
    ws.can_ton_tai()
    am = doc_agent_map(ws)
    tm = ws.task_map()
    if args.hanh == "ds":
        dong = []
        for t in ws.tasks():
            if t["Status"] in DONE_LIKE:
                continue
            gy = goi_y_agent(am, t)
            if gy:
                top = gy[0]
                dong.append([t["Task ID"], t["Task Name"], t["Status"], am[top[1]]["ten"], top[2]["lenh"],
                             "; ".join("%s" % x[2]["lenh"] for x in gy[1:3])])
            else:
                dong.append([t["Task ID"], t["Task Name"], t["Status"], "chưa khớp (người làm trực tiếp hoặc chọn bằng --agent)", "", ""])
        return "\n".join(["Gợi ý Agent cho Task chưa xong (chỉ gợi ý; chọn thật bằng `giao-agent soan <Task> --lenh ...`):", "",
                          bang_md(["Task", "Tên", "Trạng thái", "Agent gợi ý", "Lệnh gợi ý", "Lệnh khác có thể"], dong)])
    if not args.task or args.task not in tm:
        raise LoiDP("Thiếu hoặc sai Task ID (%s)." % (args.task or ""))
    t = tm[args.task]
    if t["Status"] in DONE_LIKE:
        raise LoiDP("Task %s đang '%s' — không giao thêm cho Agent." % (t["Task ID"], t["Status"]))
    muc, ak = None, None
    if args.lenh_agent:
        for k, a in am.items():
            for m in a["lenh"]:
                if m["lenh"] == args.lenh_agent:
                    ak, muc = k, m
        if not muc:
            raise LoiDP("Lệnh %s không có trong agent-map.json." % args.lenh_agent)
    else:
        gy = goi_y_agent(am, t)
        if args.agent:
            gy = [x for x in gy if x[1] == args.agent]
        if not gy:
            raise LoiDP("Không gợi ý được lệnh cho %s. Chạy `giao-agent ds` hoặc chỉ định --lenh (ví dụ /ads:report)." % t["Task ID"])
        if len(gy) > 1 and gy[0][0] == gy[1][0]:
            raise LoiDP("Task %s khớp nhiều lệnh ngang điểm: %s. Chọn một bằng --lenh." % (t["Task ID"], ", ".join(x[2]["lenh"] for x in gy[:4])))
        _, ak, muc = gy[0]
    a = am[ak]
    hs = ws.ho_so()
    wsa = (hs.get("workspace_agent") or {}).get(ak) or "THIẾU (chưa khai trong ho-so.json: workspace_agent.%s)" % ak
    canh_bao = []
    dep_dong = []
    for d in tach_id(t.get("Dependency", "")):
        dt = tm.get(d)
        if not dt:
            canh_bao.append("Dependency %s không có trong Tab 02." % d)
            continue
        dep_dong.append([d, dt["Task Name"], dt["Status"], dt.get("Link tài liệu") or "chưa có link"])
        if dt["Status"] != TT_XONG:
            canh_bao.append("Task phụ thuộc %s chưa Hoàn thành (%s): đầu vào có thể chưa đủ." % (d, dt["Status"]))
    if not (t.get("Người phụ trách") or "").strip():
        canh_bao.append("Task chưa có Người phụ trách: cần một người thật chạy và kiểm tra kết quả của Agent.")
    if not (t.get("Người duyệt") or "").strip():
        canh_bao.append("Task chưa có Người duyệt.")
    if not (t.get("Deadline") or "").strip():
        canh_bao.append("Task chưa có Deadline (Agent Điều phối không tự đặt).")

    def v(k):
        return (t.get(k) or "").strip() or "THIẾU"
    brief = [
        "Việc: %s (Task %s)" % (t["Task Name"], t["Task ID"]),
        "Chiến dịch: %s · Hoạt động: %s" % (v("Campaign ID"), v("Activity ID")),
        "Đầu vào đã có: %s" % v("Đầu vào"),
        "Đầu ra cần: %s" % v("Output"),
        "Tiêu chí hoàn thành: %s" % v("Completion Criteria"),
        "Hạn: %s" % v("Deadline"),
        "Quy tắc: chỉ dùng dữ liệu đã cung cấp; chỗ thiếu ghi THIẾU, không tự bịa số liệu, giá, chính sách hay deadline; dừng ở các điểm duyệt của Agent.",
    ]
    md = ["# Phiếu giao việc cho Agent — %s" % t["Task ID"], "",
          "_Lập ngày %s. Agent Điều phối chỉ soạn phiếu này; không tự chạy lệnh, không tự duyệt, không đổi trạng thái Task._" % today.isoformat(), "",
          bang_md(["Mục", "Nội dung"], [
              ["Task", "%s — %s (trạng thái: %s)" % (t["Task ID"], t["Task Name"], t["Status"])],
              ["Người phụ trách (người thật)", v("Người phụ trách")], ["Người duyệt", v("Người duyệt")],
              ["Agent", "%s (plugin %s)" % (a["ten"], a["plugin"])], ["Lệnh", muc["lenh"]],
              ["Thư mục làm việc của Agent", wsa], ["Đầu ra mong đợi", muc["dau_ra"]],
              ["Điểm dừng chờ người duyệt", ", ".join(muc.get("diem_dung") or []) or "không có"],
              ["Cho phép tự chạy sau khi người dùng nói \"chạy luôn\" cho đúng Task này", "có" if muc.get("tu_chay") else "KHÔNG — người dùng tự chạy lệnh"]])]
    if canh_bao:
        md += ["", "## Cảnh báo", ""] + ["- " + c for c in canh_bao]
    if dep_dong:
        md += ["", "## Đầu ra của Task phụ thuộc (đưa cho Agent làm đầu vào)", "", bang_md(["Task", "Tên", "Trạng thái", "Link"], dep_dong)]
    md += ["", "## Brief dán cho Agent", "", "```txt", muc["lenh"], *brief, "```", "",
           "## Sau khi Agent chạy xong", "",
           "1. Người phụ trách kiểm tra đầu ra và các điểm duyệt của chính Agent (Agent Điều phối không duyệt thay).",
           "2. Đưa link đầu ra vào Task: `/dieu-phoi:theo-doi %s chuyển Chờ duyệt, link <đường dẫn>`." % t["Task ID"],
           "3. Có số liệu/báo cáo: `/dieu-phoi:nhan-bao-cao` (kèm nhãn loại dữ liệu).",
           "4. Người duyệt đã ghi trên Task xác nhận thì Task mới Hoàn thành."]
    out = "\n".join(md)
    os.makedirs(ws.p("nhap", "giao-agent"), exist_ok=True)
    path = ws.p("nhap", "giao-agent", "%s.md" % t["Task ID"])
    ghi_atomic(path, out + "\n")
    ghi_phien(ws, "Soạn phiếu giao Task %s cho %s (%s); chưa chạy." % (t["Task ID"], a["ten"], muc["lenh"]), today)
    return out + "\n\n_Đã lưu: %s_" % path


def build_parser():
    p = argparse.ArgumentParser(prog="dp.py", description="Trợ lý Điều phối Marketing — lõi dữ liệu")
    p.add_argument("--ws", help="thư mục workspace (mặc định: $DIEU_PHOI_WS hoặc ./dieu-phoi-workspace)")
    p.add_argument("--ngay", help="ngày coi là 'hôm nay' (YYYY-MM-DD) — dùng khi kiểm thử/báo cáo lùi ngày")
    sp = p.add_subparsers(dest="lenh", required=True)

    a = sp.add_parser("init"); a.add_argument("--ten", default="")
    a = sp.add_parser("seed"); a.add_argument("mau"); a.add_argument("--ghi-de", action="store_true")
    sp.add_parser("status")
    a = sp.add_parser("ghi-phien"); a.add_argument("ghi_chu")
    a = sp.add_parser("ho-so"); a.add_argument("hanh", choices=["xem", "dat"]); a.add_argument("dat", nargs="*")
    a.add_argument("--loai", default="Thực tế"); a.add_argument("--nguon"); a.add_argument("--nguoi-duyet"); a.add_argument("--ly-do"); a.add_argument("--trich")
    sp.add_parser("dau-vao")
    a = sp.add_parser("ds")
    a.add_argument("--nguoi"); a.add_argument("--chien-dich"); a.add_argument("--nhom"); a.add_argument("--trang-thai"); a.add_argument("--du-an"); a.add_argument("--json", action="store_true")
    sp.add_parser("kiem-tra")
    a = sp.add_parser("qua-han"); a.add_argument("--sap-han", type=int, default=3)
    sp.add_parser("dieu-phoi")
    a = sp.add_parser("tien-do"); a.add_argument("--ghi", action="store_true", help="ghi vào Tab 04")
    sp.add_parser("timeline")
    sp.add_parser("kpi")
    a = sp.add_parser("xuat-dashboard"); a.add_argument("--thu-muc")
    a = sp.add_parser("cai-tien")
    for n in ("ma", "van-de", "bang-chung", "gia-thuyet", "hanh-dong", "kpi-kiem-tra", "nguoi-duyet-qd", "trich-qd", "ngay-danh-gia-lai", "task-id",
              "ten-task", "project-id", "campaign-id", "activity-id", "nhom", "nguoi-phu-trach", "priority", "deadline"):
        a.add_argument("--" + n)
    a = sp.add_parser("giao-agent"); a.add_argument("hanh", choices=["ds", "soan"]); a.add_argument("task", nargs="?")
    a.add_argument("--agent"); a.add_argument("--lenh", dest="lenh_agent")
    sp.add_parser("lich-su")
    a = sp.add_parser("de-xuat"); a.add_argument("hanh", choices=["them", "sua", "ds", "xem"]); a.add_argument("id", nargs="?")
    a.add_argument("--tab"); a.add_argument("--key"); a.add_argument("--set", dest="dat", action="append"); a.add_argument("--ly-do"); a.add_argument("--nguon"); a.add_argument("--trang-thai")
    a = sp.add_parser("nhap-ke-hoach"); a.add_argument("--tab", required=True); a.add_argument("--file", required=True); a.add_argument("--ly-do")
    a = sp.add_parser("duyet"); a.add_argument("ids", nargs="+"); a.add_argument("--nguoi-duyet", required=True); a.add_argument("--trich")
    a = sp.add_parser("tu-choi"); a.add_argument("id"); a.add_argument("--nguoi-duyet"); a.add_argument("--ly-do"); a.add_argument("--trich")
    a = sp.add_parser("thay-doi"); a.add_argument("hanh", choices=["doi-han", "doi-nguoi", "tam-dung"]); a.add_argument("task")
    a.add_argument("--deadline-moi"); a.add_argument("--nguoi"); a.add_argument("--keo-theo", action="store_true"); a.add_argument("--ly-do", required=True); a.add_argument("--nguon")
    a = sp.add_parser("nhan-bao-cao"); a.add_argument("--file", required=True)
    a = sp.add_parser("bao-cao"); a.add_argument("loai", choices=["ngay", "tuan", "thang", "van-hanh", "marketing"]); a.add_argument("--ghi", action="store_true")
    a = sp.add_parser("sheet"); a.add_argument("hanh", choices=["xuat", "nhap"]); a.add_argument("--tab"); a.add_argument("--file")
    return p


def chay(args):
    ws = lay_ws(args)
    today = hom_nay(args)
    L = args.lenh
    if L == "init":
        khoi_tao(ws, args.ten)
        return "Đã tạo workspace tại %s (6 tab CSV + ho-so.json + de-xuat.json)." % ws.root
    if L == "seed":
        n = nap_mau(ws, args.mau, args.ghi_de)
        return "Đã nạp bộ mẫu '%s' (%d Task, dữ liệu MÔ PHỎNG) vào %s." % (args.mau, n, ws.root)
    ws.can_ton_tai()
    if L == "status":
        return tom_tat_trang_thai(ws, today)
    if L == "ghi-phien":
        ghi_phien(ws, args.ghi_chu, today)
        return "Đã ghi chú phiên."
    if L == "ho-so":
        return cmd_ho_so(ws, args)
    if L == "dau-vao":
        rs = dau_vao(ws)
        return "\n".join("[%s] %s" % ("có" if c else "THIẾU", t) for t, c in rs) + "\n\nMục THIẾU: chưa cung cấp — không tự điền."
    if L == "ds":
        ts = loc_task(ws, args.nguoi, args.chien_dich, args.nhom, args.trang_thai, args.du_an)
        return json.dumps(ts, ensure_ascii=False, indent=1) if args.json else "%d Task\n%s" % (len(ts), bang_task(ts))
    if L == "kiem-tra":
        return in_kiem_tra(kiem_tra(ws, today))
    if L == "qua-han":
        return in_han(ws, today, args.sap_han)
    if L == "dieu-phoi":
        return in_dieu_phoi(ws, today)
    if L == "tien-do":
        rows = tinh_tien_do(ws, today)
        if args.ghi:
            ws.luu("tien-do", rows)
            lam_moi_nhan_su(ws)
        return in_tien_do(rows) + ("\n\nĐã ghi Tab 04." if args.ghi else "")
    if L == "timeline":
        return timeline(ws)
    if L == "kpi":
        return in_kpi(ws)
    if L == "xuat-dashboard":
        out, ng = xuat_dashboard(ws, today, args.thu_muc)
        return "\n".join(["Đã xuất %d bảng phẳng (chỉ đọc) ra %s:" % (len(ng), out)] +
                         ["  - %s: %d dòng%s" % (n["Bảng"], n["Số dòng"], "  ← NGUỒN TRỐNG" if not n["Số dòng"] else "") for n in ng] +
                         ["", "Tính đến ngày %s. Bảng nguon-va-ky.csv cho Dashboard biết nguồn nào trống." % today.isoformat()])
    if L == "cai-tien":
        return cmd_cai_tien(ws, args, today)
    if L == "giao-agent":
        return cmd_giao_agent(ws, args, today)
    if L == "lich-su":
        return bang_md(["Log", "Ngày", "Đối tượng", "Trường", "Cũ", "Mới", "Lý do", "Người duyệt", "Đề xuất"],
                       [[r["Log ID"], r["Ngày cập nhật"], r["Task ID"], r["Trường"], r["Giá trị cũ"], r["Giá trị mới"], r["Lý do"], r["Người phê duyệt"], r["Đề xuất ID"]] for r in ws.doc("lich-su")])
    if L == "de-xuat":
        return cmd_de_xuat(ws, args, today)
    if L == "nhap-ke-hoach":
        return cmd_nhap_ke_hoach(ws, args, today)
    if L == "duyet":
        return cmd_duyet(ws, args, today)
    if L == "tu-choi":
        return cmd_tu_choi(ws, args, today)
    if L == "thay-doi":
        if args.hanh == "doi-han" and not args.deadline_moi:
            raise LoiDP("Thiếu --deadline-moi (ngày do người phụ trách/quản lý cung cấp; Agent không tự đặt).")
        if args.hanh == "doi-nguoi" and not args.nguoi:
            raise LoiDP("Thiếu --nguoi.")
        return cmd_thay_doi(ws, args, today)
    if L == "nhan-bao-cao":
        with open(args.file, encoding="utf-8") as f:
            return nhan_bao_cao(ws, json.load(f), today)
    if L == "bao-cao":
        txt = bao_cao(ws, args.loai, today)
        if args.ghi:
            os.makedirs(ws.p("bao-cao"), exist_ok=True)
            path = ws.p("bao-cao", ten_file_bao_cao(args.loai, today))
            ghi_atomic(path, txt + "\n")
            txt += "\n\n_Đã lưu: %s_" % path
        return txt
    if L == "sheet":
        if args.hanh == "xuat":
            tabs = [TAB_ALIAS[args.tab]] if args.tab else None
            kq = sheet_xuat(ws, today, tabs)
            return "\n".join(["Đã xuất %d tab ra %s/sheets-out/ — mỗi file có 'range' và 'values' để đưa vào update_values của connector Google Sheets:" % (len(kq), ws.root)] +
                             ["  - %s: %d dòng → %s" % (ten, n, p) for _, ten, n, p in kq])
        if not args.tab or not args.file:
            raise LoiDP("sheet nhap cần --tab và --file (JSON lấy từ get_values).")
        return sheet_nhap(ws, args.tab, args.file, today)
    raise LoiDP("Lệnh chưa hỗ trợ: " + L)


def main(argv=None):
    args = build_parser().parse_args(argv)
    try:
        print(chay(args))
        return 0
    except LoiDP as e:
        print("LỖI: %s" % e, file=sys.stderr)
        return 2
    except BrokenPipeError:
        return 0


if __name__ == "__main__":
    sys.exit(main())
