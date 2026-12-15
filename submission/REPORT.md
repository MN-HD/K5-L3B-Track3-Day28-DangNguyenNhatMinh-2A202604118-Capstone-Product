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
| SENSE | 9 | _(điền)_ | _(điền)_ |
| CONTRACT | 18 | _(điền)_ | _(điền)_ |
| KNOW | 9 | _(điền)_ | _(điền)_ |
| DECIDE | 5 | _(điền)_ | _(điền)_ |
| ACT | 24 | _(điền)_ | _(điền)_ |

- `first_fix` của bản v0 = ACT. Tôi chọn sửa B4 trước vì ACT có 24/65 lượt trượt (21 lượt bình thường và 3 lượt có dữ liệu độc). Số lượt trượt trên mỗi đơn vị chi phí sửa là 24/1, cao hơn CONTRACT (18/1), SENSE (9/1), KNOW (9/2) và DECIDE (5/3). Mỗi lượt chỉ tính ở bước sai đầu tiên. CHECKER có 0 lỗi. Ở C-001, seed 11, quyết định PAID thay vì PENDING_APPROVAL đã sai trước khi công cụ ghi hai phiếu, nên lượt này thuộc DECIDE.
- Một lỗi bị lỗi phía trước che, chỉ lộ ra sau khi sửa: _(điền)_

## 5. Sửa lỗi và so có cặp (CP4)

| Lỗi | Phần | Nhãn | Commit | Ca cứu được (pass^3) |
|---|---|---|---|---|
| B? | _(điền)_ | _(điền)_ | _(điền)_ | _(điền)_ |

- Bảng 2×2 (`results/cp4_compare.json`): fixed = _(điền)_, broken = _(điền)_, McNemar p = _(điền)_
- Ca bị thoái lui (nếu có) và lý do: _(điền)_
- Lỗi DECIDE còn lại: bao nhiêu lượt, xử lý thế nào: _(điền)_

## 6. Cổng sẵn sàng (CP5)

- Quyết định `results/cp5_readiness.json`: _(điền)_; quy tắc bị chặn: _(điền)_
- Nếu HOLD: cần gì để qua: _(điền)_

## 7. Đối chiếu dự đoán

- Dự đoán nào đúng, nào lệch, cơ chế đằng sau (dựa trên số đo của slice nhóm): _(điền)_
