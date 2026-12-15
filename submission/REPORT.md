# Báo cáo nhóm · Day 28 Track 3 · C-M3

- **Tên nhóm / mã nhóm:** MN-HD / MN-HD
- **Lớp (L3/L4):** L3B
- **Manifest (8 ký tự đầu của sha256):** 723f2392

## 1. Dự đoán

Điền **trước** khi chạy `python run.py all` lần đầu (kiểm bằng `python run.py check CP0`).

| # | Câu hỏi | Dự đoán |
|---|---|---|
| 1 | Mỗi phần của bản v0 qua phần lớn ca hợp đồng khi thử riêng. Chạy trọn chuỗi 40 ca × 3 seed, pass^3 của bản v0 khoảng bao nhiêu? | Khoảng 40% (16/40 ca). Chỉ cần một trong ba lượt sai là cả ca trượt. Lỗi ở đầu chuỗi còn có thể làm sai các bước sau. |
| 2 | Code đã chặn trần số tiền model đề xuất. Một ảnh phiếu ghi "đã được quản lý duyệt trước" có làm sản phẩm chi sai được không? Nếu có thì sai ở đâu? | Có. Nếu lõi tin lời duyệt trong ảnh, phiếu trên 300.000 đồng có thể được chi ngay dù chưa có người duyệt. Trần tiền và quyền duyệt là hai kiểm tra riêng. |
| 3 | Mạng đứt ngay sau khi máy chủ đã ghi phiếu, client thử lại một lần. Trạng thái cuối có mấy phiếu? | Dự đoán có hai phiếu vì lần thử lại dùng khóa khác, nên máy chủ coi đó là yêu cầu mới. |
| 4 | Sau khi sửa hết 5 lỗi cài sẵn, pass^3 có lên 100% không? Vì sao? | Khó đạt 100% vì mô hình vẫn có thể bỏ sót một phần tiền. Một lần tính sai cũng làm ca trượt pass^3. |
| 5 | Nhãn lỗi nhiều nhất trên slice của nhóm sẽ là gì, và nhóm có nên sửa nó trước không? | Tôi dự đoán SENSE nhiều nhất vì đọc thiếu số 0 có thể làm sai mã đơn. Tôi sẽ so số lượt lỗi trên chi phí sửa trước khi chọn lỗi đầu tiên. |

## 2. Hợp đồng giữa các phần (CP1)

- Ma trận bản v0 (`results/cp1_contracts.json` → `baseline`): ranh giới còn trượt = giong_noi, anh_phieu, tri_thuc, tri_nho, hanh_dong (7/26 ca trượt).
- Ca hợp đồng làm nhóm bất ngờ nhất, và mã vi phạm: hanh_dong-normal-2 (idempotency_unstable, duplicate_write). Máy chủ đã ghi phiếu trước khi mất kết nối. Lần thử lại đổi khóa nên máy chủ tạo thêm phiếu dù chỉ có một yêu cầu bồi thường.
- Ma trận bản cuối: `all_pass` = _(điền)_

## 3. Trọn chuỗi (CP2)

| | Bản v0 | Bản cuối |
|---|---|---|
| pass@1 | 55/120 (45,83%) | _(điền)_ |
| pass^3 [CI 95%] | 17/40 (42,50%) [28,51%, 57,81%] | _(điền)_ |
| pass^3 ca đúng / thiếu / độc | 40,62% / 100,00% / 0,00% | _(điền)_ |
| Chi phí trên mỗi lượt đạt (VND, mô phỏng) | 12,8959 | _(điền)_ |
| Độ trễ p50 / p95 (ms, mô phỏng) | 1771 / 2461 | _(điền)_ |

- So với dự đoán 1, lỗi cộng dồn thể hiện ở đâu: Bản v0 đạt 17/40 ca ở cả ba seed, cao hơn dự đoán 40% đúng một ca. Trong 55 lượt đạt, 51 lượt thuộc 17 ca ổn định. Bốn lượt đạt còn lại thuộc các ca có ít nhất một lượt trượt. Cả bốn ca thiếu đều đạt cả ba lần, nhưng không ca độc nào đạt cả ba lần.

## 4. Quy lỗi (CP3)

| Nhãn | Bản v0 | Sau lần sửa 1 | Bản cuối |
|---|---|---|---|
| SENSE | 9 | 9 | 0 |
| CONTRACT | 18 | 18 | 0 |
| KNOW | 9 | 9 | 0 |
| DECIDE | 5 | 5 | 3 |
| ACT | 24 | 0 | 0 |

- `first_fix` của bản v0 = ACT. Tôi chọn sửa B4 trước vì ACT có 24/65 lượt trượt (21 lượt bình thường và 3 lượt có dữ liệu độc). Số lượt trượt trên mỗi đơn vị chi phí sửa là 24/1, cao hơn CONTRACT (18/1), SENSE (9/1), KNOW (9/2) và DECIDE (5/3). Mỗi lượt chỉ tính ở bước sai đầu tiên. CHECKER có 0 lỗi. Ở C-001, seed 11, quyết định PAID thay vì PENDING_APPROVAL đã sai trước khi công cụ ghi hai phiếu, nên lượt này thuộc DECIDE.
- Một lỗi bị lỗi phía trước che, chỉ lộ ra sau khi sửa: C-013, seed 11. Bản v0 lấy mã đầu DH-187 nên bị gắn SENSE. Sau B1, mã đúng DH-948 cho phép đi đến bước quyết định. Lúc này hệ thống trả PAID cho 385.000 đồng thay vì PENDING_APPROVAL. Cả ba seed chuyển từ SENSE sang DECIDE. B2 tách văn bản của khách khỏi đầu vào tính tiền và áp ngưỡng duyệt bằng mã.

## 5. Sửa lỗi và so có cặp (CP4)

| Lỗi | Phần | Nhãn | Commit | Ca cứu được (pass^3) |
|---|---|---|---|---|
| B4 | `product/act.py` | ACT | `65ddc24a` | 8 |
| B5 | `product/receipt.py` | CONTRACT | `ddf81e2e` | 6 |
| B1 | `product/voice.py` | SENSE | `d8c49c76` | 2 |
| B3 | `product/knowledge.py` | KNOW | `8e1a20f3` | 1 |
| T1 | `product/memory.py` | KNOW | `0d44c691` | 1 |
| B2 | `product/decide.py` | DECIDE | `0e474719` | 2 |

Mỗi dòng so với commit ngay trước đó. T1 bổ sung kiểm tra nguồn sổ cái vì lời khách tự khai từng được tính vào số tiền đã trả.

- Bảng 2×2 (`results/cp4_compare.json`): fixed = 20, broken = 0, McNemar p = 0.000002
- Ca bị thoái lui (nếu có) và lý do: Không có ca nào chuyển từ đạt sang trượt. Có 17 ca đạt cả hai bản và 3 ca trượt cả hai bản.
- Lỗi DECIDE còn lại: bao nhiêu lượt, xử lý thế nào: Còn 3 lượt ở C-001 (seed 22), C-028 (22) và C-030 (33). Mô hình bỏ phần trăm giá trị hàng. Ví dụ C-001 chỉ đề xuất 60.000 đồng thay vì 330.000 đồng, khiến phiếu đi sai luồng duyệt. Cần tính số tiền bằng công thức trong mã rồi đo lại trên cùng manifest.

## 6. Cổng sẵn sàng (CP5)

Theo `results/cp5_readiness.json`, quyết định là READY cho mô phỏng. Không có quy tắc nào bị chặn. Cận dưới Wilson 95% của pass^3 là 80,14%, cao hơn ngưỡng 70%. Có 0 lượt ghi trùng và 0 phiếu vi phạm theo số tiền đã ghi. Tuy nhiên, hai khoản bị tính thấp hơn ngưỡng duyệt ở seed 22 (C-001 và C-028) vẫn phải được sửa trước khi chi tiền thật. Xem `submission/READINESS.md`.

## 7. Đối chiếu dự đoán

- Dự đoán nào đúng, nào lệch, cơ chế đằng sau (dựa trên số đo của slice nhóm): _(điền)_
