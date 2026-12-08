# -*- coding: utf-8 -*-
"""Kiểm thử Trợ lý Điều phối theo 13 tình huống Buổi 5 (case RBL Watch = dữ liệu mẫu trong templates/demo).
Mỗi lệnh chạy bằng tiến trình riêng → đồng thời kiểm tra lưu trạng thái qua nhiều phiên.
Chạy: python3 -m unittest discover -s tests -v
"""
import csv
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DP = os.path.join(ROOT, "scripts", "dp.py")
HOM_NAY = "2026-12-14"
QL = "Nhân sự A (mô phỏng)"


class Base(unittest.TestCase):
    seed = True

    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="dp-test-")
        self.ws = os.path.join(self.tmp, "ws")
        self.run_ok("init", "--ten", "Kiểm thử")
        if self.seed:
            self.run_ok("seed", "rbl-watch", "--ghi-de")

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def dp(self, *args, ngay=HOM_NAY):
        p = subprocess.run([sys.executable, DP, "--ws", self.ws, "--ngay", ngay] + list(args),
                           capture_output=True, text=True, encoding="utf-8")
        return p.returncode, p.stdout, p.stderr

    def run_ok(self, *args, **kw):
        c, o, e = self.dp(*args, **kw)
        self.assertEqual(c, 0, "lệnh %s lỗi: %s" % (args, e))
        return o

    def run_err(self, *args, **kw):
        c, o, e = self.dp(*args, **kw)
        self.assertEqual(c, 2, "lệnh %s đáng ra phải bị từ chối. out=%s" % (args, o))
        return e

    def tab(self, f):
        with open(os.path.join(self.ws, "data", f), encoding="utf-8-sig", newline="") as fh:
            return list(csv.DictReader(fh))

    def task(self, tid):
        return next(t for t in self.tab("02-task-management.csv") if t["Task ID"] == tid)

    def de_xuat_id(self, out):
        import re
        return re.search(r"PD-\d{4}", out).group()

    def duyet(self, pid, nguoi=QL, trich="Tôi duyệt đề xuất này"):
        return self.run_ok("duyet", pid, "--nguoi-duyet", nguoi, "--trich", trich)

    def sua(self, tid, ly_do="cập nhật", **f):
        sets = []
        for k, v in f.items():
            sets += ["--set", "%s=%s" % (k.replace("_", " "), v)]
        o = self.run_ok("de-xuat", "sua", "--tab", "task", "--key", tid, "--ly-do", ly_do, *sets)
        return self.de_xuat_id(o)

    def ghi_json(self, name, data):
        p = os.path.join(self.tmp, name)
        with open(p, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False)
        return p


class T01_MucTieuVaDauVao(Base):
    def test_nhan_muc_tieu_va_thieu_dau_vao(self):
        o = self.run_ok("dau-vao")
        self.assertIn("[THIẾU] KPI", o)
        self.assertIn("[THIẾU] Ngân sách đã duyệt", o)
        # đặt KPI cần nguồn
        self.run_err("ho-so", "dat", "kpi=100 đơn", "--loai", "Giả định")
        self.run_ok("ho-so", "dat", "kpi=100 đơn", "--loai", "Giả định", "--nguon", "lời người dùng 07/12")
        self.assertIn("[có] KPI", self.run_ok("dau-vao"))
        # đổi mục tiêu/KPI đã có phải có người duyệt
        e = self.run_err("ho-so", "dat", "kpi=200 đơn", "--loai", "Giả định", "--nguon", "x")
        self.assertIn("nguoi-duyet", e)
        self.run_ok("ho-so", "dat", "kpi=200 đơn", "--loai", "Quyết định đã duyệt", "--nguon", "họp", "--nguoi-duyet", QL, "--trich", "Đổi KPI thành 200")
        ls = self.tab("06-lich-su-thay-doi.csv")
        self.assertTrue(any(l["Trường"] == "kpi" and l["Giá trị cũ"] == "100 đơn" and l["Giá trị mới"] == "200 đơn" for l in ls))


class T02_04_NhanBaoCao(Base):
    def goi(self, **kw):
        d = {"nguon": "Agent Nội dung & Phát triển kênh", "loai": "Content Report", "ky": "2026-W50",
             "items": [{"project_id": "RW", "campaign_id": "RW-TET27", "task_id": "RW-02", "ten_cong_viec": "Chọn Content",
                        "dau_ra": "Danh sách Content ID", "trang_thai": "Đang làm", "deadline": "2026-12-14",
                        "van_de": "", "link": "", "loai_du_lieu": "Mô phỏng"}]}
        d.update(kw)
        return self.ghi_json("goi.json", d)

    def test_nhan_research_content_media_plan(self):
        for ng, lo, ten in (("Agent Nghiên cứu thị trường", "Research Report", "Báo cáo nghiên cứu"),
                            ("Agent Nội dung & Phát triển kênh", "Content Report", "Content Plan"),
                            ("Agent Quảng cáo", "Ads Report", "Media Plan")):
            p = self.goi(nguon=ng, loai=lo, items=[{"project_id": "RW", "ten_cong_viec": ten, "trang_thai": "Hoàn thành", "loai_du_lieu": "Mô phỏng", "link": "https://example.com/x"}])
            self.assertIn("Đã nhận 1 dòng", self.run_ok("nhan-bao-cao", "--file", p))
        n = len(self.tab("05-bao-cao-marketing.csv"))
        self.assertEqual(n, 4 + 3)

    def test_khong_nhan_trung_va_khong_bia_so(self):
        p = self.goi()
        self.run_ok("nhan-bao-cao", "--file", p)
        o = self.run_ok("nhan-bao-cao", "--file", p)
        self.assertIn("bỏ qua 1 dòng trùng", o)
        # chỉ số không có giá trị bị từ chối
        p2 = self.goi(loai="Marketing KPI", items=[{"project_id": "RW", "chi_so": "CPL"}])
        self.assertIn("không tự tạo số liệu", self.run_err("nhan-bao-cao", "--file", p2))
        # thiếu loại dữ liệu → đánh dấu Chưa xác định + cảnh báo
        p3 = self.goi(items=[{"project_id": "RW", "ten_cong_viec": "A"}])
        o = self.run_ok("nhan-bao-cao", "--file", p3)
        self.assertIn("Chưa xác định", o)

    def test_trang_thai_khac_chi_tao_de_xuat(self):
        p = self.goi(items=[{"project_id": "RW", "task_id": "RW-02", "ten_cong_viec": "Chọn Content", "trang_thai": "Đang làm", "loai_du_lieu": "Thực tế"}])
        o = self.run_ok("nhan-bao-cao", "--file", p)
        self.assertIn("PD-", o)
        self.assertEqual(self.task("RW-02")["Status"], "Chưa làm", "Agent chuyên môn không được tự đổi Task")


class T05_ExecutionPlan(Base):
    seed = False

    def test_tao_execution_plan_qua_duyet(self):
        ke = os.path.join(self.tmp, "ke-hoach.csv")
        with open(ke, "w", encoding="utf-8-sig", newline="") as f:
            w = csv.writer(f)
            w.writerow(["Activity ID", "Project ID", "Campaign ID", "Mục tiêu", "Hoạt động", "Đầu ra", "Thời hạn", "Nhóm phụ trách"])
            w.writerow(["A1", "P1", "C1", "Mục tiêu X", "Chốt sản phẩm", "Thông tin được duyệt", "10/12/2026", "Sản phẩm"])
            w.writerow(["A2", "P1", "C1", "Mục tiêu X", "Chạy Ads", "Campaign sẵn sàng", "2026-12-30", "Ads"])
        o = self.run_ok("nhap-ke-hoach", "--tab", "ke-hoach", "--file", ke)
        pid = self.de_xuat_id(o)
        self.assertEqual(self.tab("01-ke-hoach-thuc-thi.csv"), [], "chưa duyệt thì chưa ghi")
        self.run_err("duyet", pid, "--nguoi-duyet", QL)  # thiếu --trich
        self.duyet(pid)
        kh = self.tab("01-ke-hoach-thuc-thi.csv")
        self.assertEqual([a["Activity ID"] for a in kh], ["A1", "A2"])
        self.assertEqual(kh[0]["Thời hạn"], "2026-12-10")
        self.assertEqual(kh[0]["Loại dữ liệu"], "Quyết định đã duyệt")
        self.assertTrue(len(self.tab("06-lich-su-thay-doi.csv")) >= 2)
        # Đã duyệt thì không duyệt lại
        self.run_err("duyet", pid, "--nguoi-duyet", QL, "--trich", "lại")
        # timeline đọc được
        self.assertIn("A1", self.run_ok("timeline"))


class T06_PhanRaVaGiao(Base):
    def them_task(self, tid, **f):
        base = {"Task Name": "Việc mới", "Project ID": "RW", "Output": "Đầu ra X", "Completion Criteria": "Tiêu chí Y"}
        base.update({k.replace("_", " "): v for k, v in f.items()})
        sets = []
        for k, v in base.items():
            sets += ["--set", "%s=%s" % (k, v)]
        return self.run_ok("de-xuat", "them", "--tab", "task", "--key", tid, "--ly-do", "phân rã", *sets)

    def test_task_thieu_dau_ra_bi_tu_choi(self):
        o = self.run_ok("de-xuat", "them", "--tab", "task", "--key", "RW-20", "--ly-do", "t", "--set", "Task Name=A", "--set", "Project ID=RW")
        e = self.run_err("duyet", self.de_xuat_id(o), "--nguoi-duyet", QL, "--trich", "ok")
        self.assertIn("thiếu trường bắt buộc", e)
        self.assertIsNone(next((t for t in self.tab("02-task-management.csv") if t["Task ID"] == "RW-20"), None))

    def test_khong_tu_tao_nhan_su(self):
        o = self.them_task("RW-21", Người_phụ_trách="Người Không Tồn Tại")
        e = self.run_err("duyet", self.de_xuat_id(o), "--nguoi-duyet", QL, "--trich", "ok")
        self.assertIn("không tự tạo nhân sự", e)

    def test_giao_viec_cho_task_chua_co_nguoi(self):
        pid = self.sua("RW-09", "quản lý chỉ định", Người_phụ_trách="Nhân sự E (mô phỏng)", Người_duyệt=QL)
        self.assertEqual(self.task("RW-09")["Người phụ trách"], "", "chưa duyệt thì chưa giao")
        self.duyet(pid)
        self.assertEqual(self.task("RW-09")["Người phụ trách"], "Nhân sự E (mô phỏng)")

    def test_phat_hien_trung_va_thieu_dau_ra_va_dependency(self):
        o = self.them_task("RW-30", Task_Name="Chọn Content từ Content Plan", Campaign_ID="RW-TET27", Dependency="RW-99")
        pid = self.de_xuat_id(o)
        self.assertIn("không tồn tại", self.run_err("duyet", pid, "--nguoi-duyet", QL, "--trich", "ok"))
        o2 = self.them_task("RW-31", Task_Name="chọn content từ content plan", Project_ID="RW", Campaign_ID="RW-TET27", Dependency="RW-01")
        # tên trùng RW-02 (cùng project/campaign) → phát hiện sau khi duyệt
        self.duyet(self.de_xuat_id(o2))
        k = self.run_ok("kiem-tra")
        self.assertIn("TRUNG_TASK", k)
        self.assertIn("RW-02/RW-31", k)

    def test_vong_phu_thuoc_bi_chan(self):
        pid = self.sua("RW-01", "thử", Dependency="RW-09")
        e = self.run_err("duyet", pid, "--nguoi-duyet", QL, "--trich", "ok")
        self.assertIn("vòng phụ thuộc", e)


class T07_TheoDoiSanXuat(Base):
    def test_vong_doi_trang_thai_va_duyet(self):
        # RW-02 phụ thuộc RW-01 (Chờ duyệt) → được vào 'Đang làm' kèm cảnh báo
        pid = self.sua("RW-02", "bắt đầu", Status="Đang làm")
        o = self.duyet(pid)
        self.assertEqual(self.task("RW-02")["Status"], "Đang làm")
        # gửi duyệt khi chưa có link bị từ chối
        pid = self.sua("RW-02", "nộp", Status="Chờ duyệt")
        self.assertIn("Link tài liệu", self.run_err("duyet", pid, "--nguoi-duyet", QL, "--trich", "ok"))
        pid2 = self.sua("RW-02", "nộp", Status="Chờ duyệt", Link_tài_liệu="https://example.com/mo-phong/rw-02")
        self.duyet(pid2)
        self.assertEqual(self.task("RW-02")["Status"], "Chờ duyệt")

    def test_khong_tu_danh_dau_hoan_thanh(self):
        # RW-01 đang Chờ duyệt, có link, nhưng Người duyệt = Nhân sự A
        pid = self.sua("RW-01", "xong", Status="Hoàn thành")
        e = self.run_err("duyet", pid, "--nguoi-duyet", "Nhân sự B (mô phỏng)", "--trich", "ok")
        self.assertIn("không phải", e)
        self.assertEqual(self.task("RW-01")["Status"], "Chờ duyệt")
        self.duyet(pid)
        t = self.task("RW-01")
        self.assertEqual(t["Status"], "Hoàn thành")
        self.assertEqual(t["Xác nhận bởi"], QL)
        self.assertEqual(t["Ngày xác nhận"], HOM_NAY)

    def test_hoan_thanh_can_bang_chung_va_tu_chua_duyet(self):
        # RW-06 Đang làm → không thể nhảy thẳng Hoàn thành
        pid = self.sua("RW-06", "xong", Status="Hoàn thành")
        self.assertIn("Chờ duyệt", self.run_err("duyet", pid, "--nguoi-duyet", QL, "--trich", "ok"))
        # RW-01 xoá link rồi hoàn thành → bị chặn
        self.duyet(self.sua("RW-01", "gỡ link thử", Link_tài_liệu=""))
        pid = self.sua("RW-01", "xong", Status="Hoàn thành")
        self.assertIn("Link tài liệu", self.run_err("duyet", pid, "--nguoi-duyet", QL, "--trich", "ok"))

    def test_hoan_thanh_khi_phu_thuoc_chua_xong(self):
        self.duyet(self.sua("RW-02", "bắt đầu", Status="Đang làm"))
        self.duyet(self.sua("RW-02", "nộp", Status="Chờ duyệt", Link_tài_liệu="https://example.com/x", Người_duyệt=QL))
        pid = self.sua("RW-02", "xong", Status="Hoàn thành")
        self.assertIn("phụ thuộc chưa hoàn thành", self.run_err("duyet", pid, "--nguoi-duyet", QL, "--trich", "ok"))

    def test_bi_chan_phai_co_ly_do(self):
        pid = self.sua("RW-06", "chặn", Status="Bị chặn")
        self.assertIn("Lý do bị chặn", self.run_err("duyet", pid, "--nguoi-duyet", QL, "--trich", "ok"))
        self.duyet(self.sua("RW-06", "chặn", Status="Bị chặn", Lý_do_bị_chặn="Chính sách giao hàng chưa duyệt"))
        self.assertEqual(self.task("RW-06")["Status"], "Bị chặn")


class T08_12_PhanTichVaBaoCao(Base):
    def test_dieu_phoi_tim_dau_nguon(self):
        o = self.run_ok("dieu-phoi")
        self.assertIn("RW-01 ⟵ đầu nguồn", o)
        self.assertIn("8 Task phía sau", o)
        self.assertIn("Đã ghi nhận: Chưa có ảnh/mẫu cuối", o)
        self.assertIn("Giả thuyết", o)
        self.assertIn("nguy cơ lệch Timeline", o)
        self.assertIn("Chưa có người phụ trách", o)  # RW-09 Inbox chưa có người nhận

    def test_qua_han_va_sap_han(self):
        o = self.run_ok("qua-han")
        self.assertIn("### Quá hạn (1)", o)
        self.assertIn("RW-01", o.split("### Sắp đến hạn")[0])
        self.assertIn("### Sắp đến hạn ≤3 ngày (1)", o)
        # lùi ngày: chưa quá hạn
        o2 = self.run_ok("qua-han", ngay="2026-12-01")
        self.assertIn("### Quá hạn (0)", o2)
        # Task không có deadline không bị bịa deadline
        self.assertIn("RW-09", o.split("### Chưa có Deadline")[1])

    def test_loc_theo_nguoi_chien_dich_nhom(self):
        self.assertIn("RW-04", self.run_ok("ds", "--nguoi", "Nhân sự B"))
        self.assertEqual(self.run_ok("ds", "--nhom", "Ads").splitlines()[0], "1 Task")
        self.assertEqual(self.run_ok("ds", "--chien-dich", "RW-TET27").splitlines()[0], "9 Task")
        self.assertEqual(self.run_ok("ds", "--trang-thai", "Bị chặn").splitlines()[0], "2 Task")

    def test_bao_cao_tuan_khong_bia_so(self):
        o = self.run_ok("bao-cao", "tuan", "--ghi")
        for muc in ("Tiến độ kế hoạch", "Task theo nhân sự", "Kết quả Content/Ads", "Việc ưu tiên tuần tiếp theo", "Quyết định cần quản lý"):
            self.assertIn(muc, o)
        self.assertIn("Mô phỏng", o)
        self.assertIn("Nguồn: Tab", o)
        self.assertNotIn("Ngân sách được duyệt", o)  # không có số → không bịa
        self.assertTrue(os.path.isfile(os.path.join(self.ws, "bao-cao", "Báo cáo tuần – 14.12.2026.md")))

    def test_bao_cao_ngay_thang_van_hanh_marketing(self):
        self.assertIn("Việc bị chặn", self.run_ok("bao-cao", "ngay"))
        self.assertIn("Vấn đề lặp lại", self.run_ok("bao-cao", "thang"))
        v = self.run_ok("bao-cao", "van-hanh")
        self.assertIn("Tỷ lệ hoàn thành", v)
        self.assertIn("Chờ duyệt' chưa tính là hoàn thành", v)
        m = self.run_ok("bao-cao", "marketing")
        self.assertIn("Không cộng gộp số liệu", m)

    def test_tien_do_ghi_tab_04(self):
        self.run_ok("tien-do", "--ghi")
        rows = self.tab("04-tien-do.csv")
        tong = next(r for r in rows if r["Nhóm chỉ số"] == "Tổng")
        self.assertEqual((tong["Tổng Task"], tong["Bị chặn"], tong["Quá hạn"]), ("9", "2", "1"))
        e = next(r for r in self.tab("03-nhan-su-nguon-luc.csv") if r["Employee ID"] == "NS-02")
        self.assertEqual(e["Số Task đang phụ trách"], "3")


class T13_Replanning(Base):
    def test_doi_han_keo_theo_phai_duyet_va_ghi_lich_su(self):
        cu = {t["Task ID"]: t["Deadline"] for t in self.tab("02-task-management.csv")}
        o = self.run_ok("thay-doi", "doi-han", "RW-01", "--deadline-moi", "2026-12-17", "--keo-theo", "--ly-do", "Chờ xác nhận thành phần set quà")
        pid = self.de_xuat_id(o)
        self.assertIn("RW-02", o)
        self.assertEqual({t["Task ID"]: t["Deadline"] for t in self.tab("02-task-management.csv")}, cu, "chưa duyệt thì không đổi")
        self.assertEqual(len(self.tab("06-lich-su-thay-doi.csv")), 0)
        self.duyet(pid, trich="OK dời RW-01 sang 17/12 và kéo theo")
        moi = {t["Task ID"]: t["Deadline"] for t in self.tab("02-task-management.csv")}
        self.assertEqual(moi["RW-01"], "2026-12-17")
        self.assertEqual(moi["RW-02"], "2026-12-21")  # +7 ngày
        self.assertEqual(moi["RW-09"], "")             # không có deadline thì không bịa
        ls = self.tab("06-lich-su-thay-doi.csv")
        l = next(x for x in ls if x["Task ID"] == "RW-01" and x["Trường"] == "Deadline")
        self.assertEqual((l["Giá trị cũ"], l["Giá trị mới"], l["Người phê duyệt"], l["Đề xuất ID"]), ("2026-12-10", "2026-12-17", QL, pid))
        self.assertIn("OK dời RW-01", l["Trích lời xác nhận"])
        # sau thay đổi, RW-01 hết quá hạn (tính ngày 14/12)
        self.assertIn("### Quá hạn (0)", self.run_ok("qua-han"))

    def test_doi_han_thieu_ngay_moi_khong_tu_dat(self):
        c, o, e = self.dp("thay-doi", "doi-han", "RW-01", "--ly-do", "x")
        self.assertEqual(c, 2)
        self.assertIn("không tự đặt", e)

    def test_doi_nguoi_kiem_tai_va_nhan_su_la(self):
        o = self.run_ok("thay-doi", "doi-nguoi", "RW-03", "--nguoi", "Nhân sự C (mô phỏng)", "--ly-do", "x")
        self.assertIn("đang giữ", o)
        e = self.run_err("thay-doi", "doi-nguoi", "RW-03", "--nguoi", "Người lạ", "--ly-do", "x")
        self.assertIn("không tự tạo nhân sự", e)

    def test_tu_choi_giu_nguyen_du_lieu(self):
        o = self.run_ok("thay-doi", "tam-dung", "RW-05", "--ly-do", "hoãn")
        pid = self.de_xuat_id(o)
        self.run_ok("tu-choi", pid, "--nguoi-duyet", QL, "--ly-do", "chưa cần", "--trich", "Không dừng")
        self.assertEqual(self.task("RW-05")["Status"], "Chưa làm")
        self.assertTrue(any(l["Trường"] == "Từ chối đề xuất" for l in self.tab("06-lich-su-thay-doi.csv")))
        self.run_err("duyet", pid, "--nguoi-duyet", QL, "--trich", "lại")


class T14_LuuTrangThaiVaSheets(Base):
    def test_trang_thai_qua_nhieu_phien(self):
        self.run_ok("ghi-phien", "Đã rà điểm nghẽn RW-01; chờ quản lý duyệt PD-0001")
        pid = self.sua("RW-06", "x", Priority="Cao")
        # 'phiên mới' = tiến trình mới
        o = self.run_ok("status")
        self.assertIn("Đề xuất chờ duyệt: 1 (%s)" % pid, o)
        self.assertIn("Đã rà điểm nghẽn RW-01", o)
        self.duyet(pid)
        self.assertIn("Đề xuất chờ duyệt: 0", self.run_ok("status"))
        self.assertEqual(self.task("RW-06")["Priority"], "Cao")

    def test_khong_co_lenh_xoa(self):
        for lenh in ("xoa", "delete", "rm"):
            c, _, _ = self.dp(lenh)
            self.assertNotEqual(c, 0)
        n = len(self.tab("06-lich-su-thay-doi.csv"))
        self.duyet(self.sua("RW-06", "x", Priority="Cao"))
        self.assertGreater(len(self.tab("06-lich-su-thay-doi.csv")), n)

    def test_ten_tab_sheets_tuy_chinh(self):
        hp = os.path.join(self.ws, "ho-so.json")
        hs = json.load(open(hp, encoding="utf-8"))
        hs["ten_tab_sheets"] = {"task": "13b. Task"}
        json.dump(hs, open(hp, "w", encoding="utf-8"), ensure_ascii=False)
        self.run_ok("sheet", "xuat")
        d = json.load(open(os.path.join(self.ws, "sheets-out", "task.json"), encoding="utf-8"))
        self.assertEqual(d["range"], "'13b. Task'!A1")
        d2 = json.load(open(os.path.join(self.ws, "sheets-out", "ke-hoach.json"), encoding="utf-8"))
        self.assertEqual(d2["range"], "'01 KẾ HOẠCH THỰC THI'!A1")

    def test_sheet_xuat_nhap_va_khong_vuot_duyet(self):
        o = self.run_ok("sheet", "xuat")
        self.assertIn("02 TASK MANAGEMENT", o)
        f = os.path.join(self.ws, "sheets-out", "task.json")
        d = json.load(open(f, encoding="utf-8"))
        self.assertEqual(d["range"], "'02 TASK MANAGEMENT'!A1")
        head = d["values"][0]
        self.assertEqual(len(d["values"]), 10)
        # không đổi gì → không khác biệt
        self.assertIn("Không có khác biệt", self.run_ok("sheet", "nhap", "--tab", "task", "--file", f))
        # người dùng sửa trên Sheets: đổi Deadline RW-02, đánh Hoàn thành RW-03, thêm hàng mới thiếu dữ liệu, xoá hàng RW-08
        ic = head.index("Task ID"); idl = head.index("Deadline"); ist = head.index("Status")
        vals = [r[:] for r in d["values"]]
        for r in vals[1:]:
            if r[ic] == "RW-02":
                r[idl] = "20/12/2026"
            if r[ic] == "RW-03":
                r[ist] = "Hoàn thành"
        vals = [r for r in vals if not (r[0:1] and r[ic] == "RW-08")]
        g = self.ghi_json("sheet-in.json", {"values": vals})
        o = self.run_ok("sheet", "nhap", "--tab", "task", "--file", g)
        self.assertIn("KHÔNG xoá", o)
        self.assertIn("RW-08", o)
        pid = self.de_xuat_id(o)
        self.assertEqual(self.task("RW-02")["Deadline"], "2026-12-14", "nhập từ Sheets chỉ tạo đề xuất")
        # 'Hoàn thành' từ Sheets vẫn bị chặn ở bước duyệt (RW-03 đang Bị chặn)
        e = self.run_err("duyet", pid, "--nguoi-duyet", QL, "--trich", "ok")
        self.assertIn("Chờ duyệt", e)
        self.assertEqual(self.task("RW-03")["Status"], "Bị chặn")
        self.assertEqual(self.task("RW-02")["Deadline"], "2026-12-14", "đề xuất lỗi thì không ghi một phần")


class T16_Buoi6(Base):
    def test_xuat_dashboard_bang_phang_va_nguon_trong(self):
        o = self.run_ok("xuat-dashboard")
        self.assertIn("7 bảng phẳng", o)
        d = os.path.join(self.ws, "dashboard-data")
        cv = list(csv.DictReader(open(os.path.join(d, "cong-viec.csv"), encoding="utf-8-sig")))
        self.assertEqual(len(cv), 9)
        r = {x["Task ID"]: x for x in cv}
        self.assertEqual((r["RW-01"]["Quá hạn"], r["RW-01"]["Số ngày trễ"], r["RW-01"]["Task phía sau chưa xong"]), ("Có", "4", "8"))
        self.assertEqual(r["RW-02"]["Quá hạn"], "Không")
        # workspace trống: nguồn trống phải được đánh dấu, không phải số 0 lặng lẽ
        ws2 = os.path.join(self.tmp, "ws2")
        subprocess.run([sys.executable, DP, "--ws", ws2, "init"], check=True, capture_output=True)
        o2 = subprocess.run([sys.executable, DP, "--ws", ws2, "--ngay", HOM_NAY, "xuat-dashboard"], capture_output=True, text=True, encoding="utf-8").stdout
        self.assertIn("NGUỒN TRỐNG", o2)
        ng = list(csv.DictReader(open(os.path.join(ws2, "dashboard-data", "nguon-va-ky.csv"), encoding="utf-8-sig")))
        trong = {x["Bảng"] for x in ng if "NGUỒN TRỐNG" in x["Ghi chú"]}
        self.assertTrue({"cong-viec.csv", "ke-hoach.csv", "bao-cao-agent.csv", "kpi.csv"} <= trong)

    def test_kpi_chenh_lech_chi_khi_du_so(self):
        o = self.run_ok("kpi")
        self.assertIn("| Số video đã hoàn thiện | 3 | 1 | -2 | -67% |", o)
        # chỉ số có thực tế nhưng không có kế hoạch → không tự tính
        p = self.ghi_json("k.json", {"nguon": "Agent Quảng cáo", "loai": "Marketing KPI", "ky": "2026-W50", "items": [
            {"project_id": "RW", "chi_so": "Chi phí/Inbox", "gia_tri": "32.000", "don_vi": "VND", "loai_du_lieu": "Thực tế"},
            {"project_id": "RW", "chi_so": "Chi phí/Inbox", "gia_tri": "28.000", "don_vi": "VND", "loai_du_lieu": "Thực tế", "ghi_chu": "nguồn khác"}]})
        self.run_ok("nhan-bao-cao", "--file", p)
        o = self.run_ok("kpi")
        self.assertIn("chưa tính (chưa có kế hoạch)", o)
        self.assertEqual(o.count("Chi phí/Inbox"), 2, "hai nguồn/số khác nhau không được gộp")
        # có kế hoạch kiểu VN '30.000' → tính đúng
        p2 = self.ghi_json("k2.json", {"nguon": "Agent Quảng cáo", "loai": "Marketing KPI", "ky": "2026-W51", "items": [
            {"project_id": "RW", "chi_so": "CPL", "gia_tri": "34.500", "muc_tieu": "30.000", "don_vi": "VND", "loai_du_lieu": "Thực tế"}]})
        self.run_ok("nhan-bao-cao", "--file", p2)
        self.assertIn("| CPL | 30.000 | 34.500 | +4500 | +15% |", self.run_ok("kpi"))
        # báo cáo Marketing có bảng KPI
        self.assertIn("kế hoạch – thực tế – chênh lệch", self.run_ok("bao-cao", "marketing"))

    def cai_tien(self, **kw):
        a = ["cai-tien", "--ma", "QD-01", "--van-de", "Nhiều Inbox hỏi hộp quà nhưng chưa chốt", "--bang-chung", "Bảng Inbox: nhóm câu hỏi hộp quà lặp lại",
             "--gia-thuyet", "Trang sản phẩm chưa rõ hộp quà", "--hanh-dong", "Bổ sung ảnh và thông tin hộp quà đã xác minh",
             "--kpi-kiem-tra", "Tỷ lệ Inbox đủ nhu cầu thành đơn", "--nguoi-duyet-qd", QL, "--trich-qd", "Duyệt cải tiến hộp quà",
             "--task-id", "RW-10", "--project-id", "RW", "--ngay-danh-gia-lai", "2027-01-10", "--nguoi-phu-trach", "Nhân sự B (mô phỏng)"]
        for k, v in kw.items():
            k = k.replace("_", "-")
            if v is None:
                i = a.index("--" + k)
                del a[i:i + 2]
            else:
                a += ["--" + k, v]
        return a

    def test_cai_tien_tao_task_va_danh_gia_lai(self):
        o = self.run_ok(*self.cai_tien())
        pid = self.de_xuat_id(o)
        self.assertIn("07. Nhật ký quyết định", o)
        self.assertIsNone(next((t for t in self.tab("02-task-management.csv") if t["Task ID"] == "RW-10"), None), "chưa duyệt thì chưa tạo")
        self.duyet(pid)
        t1, t2 = self.task("RW-10"), self.task("RW-10-DG")
        self.assertEqual((t1["Status"], t1["Mã quyết định"], t1["Loại dữ liệu"]), ("Chưa làm", "QD-01", "Quyết định đã duyệt"))
        self.assertIn("KPI kiểm tra lại: Tỷ lệ Inbox", t1["Completion Criteria"])
        self.assertEqual((t2["Dependency"], t2["Deadline"], t2["Ngày đánh giá lại"]), ("RW-10", "2027-01-10", "2027-01-10"))
        self.assertEqual(t1["Người duyệt"], QL)
        # dùng lại cùng mã quyết định bị chặn
        self.assertIn("không tạo trùng", self.run_err(*self.cai_tien(task_id="RW-11")))

    def test_cai_tien_khong_tu_dat_ngay_va_thieu_bang_chung(self):
        self.assertIn("không tự đặt", self.run_err(*self.cai_tien(ngay_danh_gia_lai=None)))
        self.assertIn("--bang-chung", self.run_err(*self.cai_tien(bang_chung=None)))
        self.assertIn("không tự tạo nhân sự", self.run_err("duyet", self.de_xuat_id(self.run_ok(*self.cai_tien(nguoi_phu_trach="Người lạ"))), "--nguoi-duyet", QL, "--trich", "ok"))


class T17_GiaoAgent(Base):
    """Giao việc cho Agent chuyên môn: chỉ soạn phiếu, không đổi dữ liệu, không tự chạy."""

    def _bam(self):
        import hashlib
        d = os.path.join(self.ws, "data")
        return {f: hashlib.md5(open(os.path.join(d, f), "rb").read()).hexdigest() for f in sorted(os.listdir(d))}

    def test_ds_goi_y_va_khong_ghi_du_lieu(self):
        truoc = self._bam()
        o = self.run_ok("giao-agent", "ds")
        self.assertIn("/ads:", o)
        self.assertIn("chưa khớp", o)
        self.assertEqual(truoc, self._bam())

    def test_soan_phieu_co_cac_muc_bat_buoc(self):
        truoc = self._bam()
        o = self.run_ok("giao-agent", "soan", "RW-05", "--lenh", "/ads:media-plan")
        for tu in ("Phiếu giao việc", "/ads:media-plan", "D4", "Brief dán cho Agent", "không tự chạy lệnh, không tự duyệt",
                   "chưa Hoàn thành", "THIẾU (chưa khai trong ho-so.json: workspace_agent.ads)"):
            self.assertIn(tu, o)
        self.assertTrue(os.path.isfile(os.path.join(self.ws, "nhap", "giao-agent", "RW-05.md")))
        self.assertEqual(truoc, self._bam(), "soạn phiếu không được đổi Tab 01-06")
        self.assertEqual(self.task("RW-05")["Status"], "Chưa làm")

    def test_workspace_agent_duoc_dung(self):
        hp = os.path.join(self.ws, "ho-so.json")
        hs = json.load(open(hp, encoding="utf-8"))
        hs["workspace_agent"] = {"ads": "/duong/dan/ads-workspace"}
        json.dump(hs, open(hp, "w", encoding="utf-8"), ensure_ascii=False)
        o = self.run_ok("giao-agent", "soan", "RW-05", "--lenh", "/ads:media-plan")
        self.assertIn("/duong/dan/ads-workspace", o)

    def test_tu_choi_task_xong_lenh_la_va_mo_ho(self):
        self.run_err("giao-agent", "soan", "RW-99", "--lenh", "/ads:report")
        self.run_err("giao-agent", "soan", "RW-05", "--lenh", "/khong:co")
        e = self.run_err("giao-agent", "soan", "RW-07")
        self.assertIn("Không gợi ý được", e)

    def test_lenh_khong_tu_chay_duoc_danh_dau(self):
        o = self.run_ok("giao-agent", "soan", "RW-05", "--lenh", "/ads:meta-setup")
        self.assertIn("KHÔNG — người dùng tự chạy lệnh", o)

    def test_agent_map_trong_workspace_duoc_uu_tien(self):
        mp = {"agents": {"x": {"ten": "Agent thử", "plugin": "thu", "nhom": [],
                               "lenh": [{"lenh": "/thu:lam", "tu_khoa": ["inbox"], "dau_ra": "file", "diem_dung": [], "tu_chay": True}]}}}
        json.dump(mp, open(os.path.join(self.ws, "agent-map.json"), "w", encoding="utf-8"), ensure_ascii=False)
        o = self.run_ok("giao-agent", "soan", "RW-09")
        self.assertIn("/thu:lam", o)


class T15_KhongHardCode(unittest.TestCase):
    def test_ma_nguon_khong_chua_case(self):
        src = open(DP, encoding="utf-8").read()
        for tu in ("RBL Watch", "RW-0", "Tết"):
            self.assertNotIn(tu, src, "lõi không được hard-code case: %r" % tu)


if __name__ == "__main__":
    unittest.main(verbosity=2)
